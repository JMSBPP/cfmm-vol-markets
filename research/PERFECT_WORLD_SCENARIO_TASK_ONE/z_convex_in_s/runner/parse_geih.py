"""Auto-detecting GEIH Ocupados parser (scratch prototype for runner/dane.py).
Aggregates ONLY (Ley 79/1993): weighted mean INGLABO, employed total, occupation shares.
Handles: semicolon (2016-2021 area-split) vs comma (2022+ single national);
factor names fex_c_2011 / FEX_C18 / FEX_C; OFICIO (CIUO-88) vs OFICIO_C8 (CIUO-08)."""
import zipfile, io, csv, json, sys, re, math
from collections import defaultdict


def _open_csv_zip(zip_path):
    """Return a ZipFile that directly contains the module CSVs.
    2022-05/-09/-10 ship nested: outer zip holds GEIH_*_Marco_2018/{CSV.zip|'CSV 4.zip',DTA.zip,SAV.zip}.
    2021-09 csv upload (fid 20676) is malformed (space-mangled, unaligned rows);
    the clean alternative is the Stata zip 'Septiembre.zip' (fid 20772) -> handled by parse_zip_dta."""
    z = zipfile.ZipFile(zip_path)
    allcsv = [n for n in z.namelist() if n.lower().endswith('.csv')]
    if allcsv:
        return z, False
    inner = [n for n in z.namelist()
             if n.split('/')[-1].lower().startswith('csv') and n.lower().endswith('.zip')]
    if inner:
        return zipfile.ZipFile(io.BytesIO(z.read(inner[0]))), True
    return z, False


def parse_zip_dta(zip_path):
    """Stata fallback (2021-09): aggregate Cabecera+Resto Ocupados .dta via pandas.
    Same output schema as parse_zip. OCI arrives as value label 'Población ocupada'."""
    import pandas as pd
    z = zipfile.ZipFile(zip_path)
    entries = [n for n in z.namelist() if n.lower().endswith('.dta')
               and 'ocupados' in n.split('/')[-1].lower()
               and 'desocupados' not in n.split('/')[-1].lower()
               and 'no ocupados' not in n.split('/')[-1].lower()]
    entries = [n for n in entries if 'cabecera' in n.lower() or 'resto' in n.lower()]
    if not entries:
        raise ValueError(f'no Ocupados dta in {zip_path}: {z.namelist()[:8]}')
    agg = {
        'n_rows': 0, 'n_employed': 0,
        'sum_fex_all': 0.0, 'sum_fex_inglabo_pos': 0.0, 'sum_fex_x_inglabo_pos': 0.0,
        'sum_fex_inglabo_nonneg': 0.0, 'sum_fex_x_inglabo_nonneg': 0.0,
        'n_inglabo_pos': 0, 'n_inglabo_zero': 0, 'n_inglabo_missing': 0,
        'occ_fex': defaultdict(float), 'occ_code_var': 'OFICIO', 'factor_var': None,
        'delim': 'dta', 'entries': entries, 'source_format': 'stata_dta',
        'nested_zip': False, 'emp': defaultdict(_emp_bucket),
    }
    for n in entries:
        with z.open(n) as f:
            df = pd.read_stata(f)
        cols = {c.upper(): c for c in df.columns}
        c_ing = cols.get('INGLABO')
        c_fac = next((cols[k] for k in ('FEX_C18', 'FEX_C_2011', 'FEX_C', 'FEX') if k in cols), None)
        c_occ = cols.get('OFICIO_C8', cols.get('OFICIO'))
        c_oci = cols.get('OCI')
        if c_ing is None or c_fac is None:
            raise ValueError(f'missing INGLABO/factor in {n}')
        agg['factor_var'] = c_fac
        agg['occ_code_var'] = c_occ
        if c_oci is not None:
            oci = df[c_oci]
            if oci.dtype == object or str(oci.dtype) == 'category':
                mask = oci.astype(str).str.strip().str.lower().eq('población ocupada')
            else:
                mask = pd.to_numeric(oci, errors='coerce').eq(1)
            df = df[mask]
        fac = pd.to_numeric(df[c_fac], errors='coerce')
        fac = fac.where(fac.abs() < 1e30)  # DBL_MAX missing sentinel guard
        keep = fac.notna() & (fac > 0)
        df = df[keep]; fac = fac[keep]
        agg['n_rows'] += len(df)
        agg['n_employed'] += len(df)
        agg['sum_fex_all'] += float(fac.sum())
        if c_occ is not None:
            occ = df[c_occ].astype(str).str.strip()
            ok = occ.ne('') & occ.ne('.') & occ.ne('nan')
            grp = pd.to_numeric(df.loc[ok, c_fac], errors='coerce').groupby(occ[ok]).sum()
            for code, w in grp.items():
                agg['occ_fex'][str(code)] += float(w)
        ing = pd.to_numeric(df[c_ing], errors='coerce')
        ing = ing.where(ing.abs() < 1e30)  # DBL_MAX missing sentinel guard
        agg['n_inglabo_missing'] += int(ing.isna().sum())
        pos = ing > 0
        agg['n_inglabo_pos'] += int(pos.sum())
        agg['sum_fex_inglabo_pos'] += float(fac[pos].sum())
        agg['sum_fex_x_inglabo_pos'] += float((fac[pos] * ing[pos]).sum())
        nonneg = ing >= 0
        agg['n_inglabo_zero'] += int((ing == 0).sum())
        agg['sum_fex_inglabo_nonneg'] += float(fac[nonneg].sum())
        agg['sum_fex_x_inglabo_nonneg'] += float((fac[nonneg] * ing[nonneg]).sum())
        # employee wage P6500 over P6430 in {1,2,3}
        c_6430, c_6500 = cols.get('P6430'), cols.get('P6500')
        if c_6430 is not None and c_6500 is not None:
            v6430 = df[c_6430]
            if v6430.dtype == object or str(v6430.dtype) == 'category':
                emask = v6430.astype(str).str.strip().str.lower().isin(_EMP_LABELS)
            else:
                emask = pd.to_numeric(v6430, errors='coerce').isin([1, 2, 3])
            edf = df[emask]; efac = fac[emask]
            b = agg['emp'][_area_of(n)]
            b['n_emp_rows'] += len(edf)
            b['emp_fex_total'] += float(efac.sum())
            p = pd.to_numeric(edf[c_6500], errors='coerce')
            p = p.where(p.abs() < 1e30)  # DBL_MAX missing sentinel guard
            b['n_emp_nonmissing'] += int(p.notna().sum())
            epos = p > 0
            b['n_emp_pos'] += int(epos.sum())
            b['emp_fex_pos'] += float(efac[epos].sum())
            b['emp_fex_x_pos'] += float((efac[epos] * p[epos]).sum())
    return _finalize(agg)


def _emp_bucket():
    return {'n_emp_rows': 0, 'n_emp_nonmissing': 0, 'n_emp_pos': 0,
            'emp_fex_total': 0.0, 'emp_fex_pos': 0.0, 'emp_fex_x_pos': 0.0}


def _area_of(name):
    b = name.split('/')[-1].lower()
    if 'cabecera' in b: return 'cabecera'
    if 'resto' in b: return 'resto'
    return 'national'


_EMP_LABELS = {'obrero o empleado de empresa particular', 'obrero o empleado del gobierno',
               'empleado doméstico', 'empleado domestico'}


def _finalize(agg):
    out = {k: v for k, v in agg.items() if k not in ('occ_fex', 'emp')}
    out['occ_fex'] = dict(agg['occ_fex'])
    out['wmean_inglabo_pos'] = (agg['sum_fex_x_inglabo_pos'] / agg['sum_fex_inglabo_pos']
                                if agg['sum_fex_inglabo_pos'] else None)
    out['wmean_inglabo_nonneg'] = (agg['sum_fex_x_inglabo_nonneg'] / agg['sum_fex_inglabo_nonneg']
                                   if agg['sum_fex_inglabo_nonneg'] else None)
    out['employed_total'] = agg['sum_fex_all']
    tot_occ = sum(agg['occ_fex'].values())
    out['occ_shares'] = {k: v / tot_occ for k, v in agg['occ_fex'].items()} if tot_occ else {}
    # employee-wage (P6500 over P6430 in {1,2,3}) — Q14 candidate series (a)
    emp = agg.get('emp', {})
    tot = _emp_bucket()
    by_area = {}
    for area, b in emp.items():
        for k in tot: tot[k] += b[k]
        by_area[area] = dict(b)
        by_area[area]['coverage_frac'] = b['n_emp_nonmissing'] / b['n_emp_rows'] if b['n_emp_rows'] else None
        by_area[area]['wmean_pos'] = b['emp_fex_x_pos'] / b['emp_fex_pos'] if b['emp_fex_pos'] else None
    out['n_emp'] = tot['emp_fex_total']            # fex-weighted employee total
    out['n_emp_rows'] = tot['n_emp_rows']
    out['emp_coverage_frac'] = tot['n_emp_nonmissing'] / tot['n_emp_rows'] if tot['n_emp_rows'] else None
    out['emp_coverage_frac_fex'] = tot['emp_fex_pos'] / tot['emp_fex_total'] if tot['emp_fex_total'] else None
    out['p6500_wmean_emp'] = tot['emp_fex_x_pos'] / tot['emp_fex_pos'] if tot['emp_fex_pos'] else None
    out['p6500_by_area'] = by_area
    return out


def _sniff_delim(header_line):
    return ';' if header_line.count(';') > header_line.count(',') else ','


def _find_col(cols, *candidates):
    up = {c.upper().strip(): c for c in cols}
    for cand in candidates:
        if cand.upper() in up:
            return up[cand.upper()]
    # substring fallback for factor
    for c in cols:
        cu = c.upper().strip()
        for cand in candidates:
            if cand.upper() in cu:
                return c
    return None


_THOUS = re.compile(r'^[1-9]\d{0,2}(,\d{3})+(\.\d+)?$')


def _num(x, delim=','):
    x = (x or '').strip()
    if x in ('', '.', ' ', 'NA', 'NaN'):
        return None
    if _THOUS.fullmatch(x):
        # US-style thousands commas (GEIH 2021-11 P6500 exports '908,526'=908526,
        # '1,286,000'=1286000; verified vs plain INGLABO in same rows).
        x = x.replace(',', '')
    elif delim == ';' and ',' in x:
        x = x.replace(',', '.')  # Colombian decimal comma in semicolon files
    try:
        v = float(x)
    except ValueError:
        return None
    # DANE missing-value sentinel: 2017-09..12 CSV exports encode missing
    # P6500/INGLABO as DBL_MAX (1.79769313486232e+308). Non-finite or
    # |v| >= 1e30 is never a legitimate wage/factor value -> treat as missing.
    if not math.isfinite(v) or abs(v) >= 1e30:
        return None
    return v


def parse_zip(zip_path):
    z, nested = _open_csv_zip(zip_path)
    allcsv = [n for n in z.namelist() if n.lower().endswith('.csv')]
    if not allcsv and any(n.lower().endswith('.dta') for n in zipfile.ZipFile(zip_path).namelist()):
        return parse_zip_dta(zip_path)
    base = {n: n.split('/')[-1].lower() for n in allcsv}
    entries = [n for n in allcsv if 'ocupados' in base[n]
               and 'desocupados' not in base[n] and 'no ocupados' not in base[n]]
    # area-split layout (2016-2021): national = Cabecera + Resto; drop the Área metro subset
    if any('cabecera' in base[n] for n in entries):
        entries = [n for n in entries if 'cabecera' in base[n] or 'resto' in base[n]]
    if not entries:
        raise ValueError(f'no Ocupados CSV in {zip_path}: {z.namelist()[:8]}')
    agg = {'nested_zip': nested, 'source_format': 'csv',
        'n_rows': 0, 'n_employed': 0,
        'sum_fex_all': 0.0, 'sum_fex_inglabo_pos': 0.0, 'sum_fex_x_inglabo_pos': 0.0,
        'sum_fex_inglabo_nonneg': 0.0, 'sum_fex_x_inglabo_nonneg': 0.0,
        'n_inglabo_pos': 0, 'n_inglabo_zero': 0, 'n_inglabo_missing': 0,
        'occ_fex': defaultdict(float), 'occ_code_var': None, 'factor_var': None,
        'delim': None, 'entries': entries, 'emp': defaultdict(_emp_bucket),
    }
    for n in entries:
        raw = z.read(n).decode('utf-8-sig', errors='replace')
        lines = raw.split('\n')
        delim = _sniff_delim(lines[0])
        agg['delim'] = delim
        rdr = csv.reader(io.StringIO(raw), delimiter=delim)
        cols = next(rdr)
        cols = [c.strip().lstrip('\ufeff') for c in cols]
        c_ing = _find_col(cols, 'INGLABO')
        c_oci = _find_col(cols, 'OCI')
        c_fac = _find_col(cols, 'FEX_C18', 'FEX_C', 'fex_c_2011', 'FEX_C_2011', 'fex')
        c_occ = _find_col(cols, 'OFICIO_C8', 'OFICIO')
        c_6430 = _find_col(cols, 'P6430')
        c_6500 = _find_col(cols, 'P6500')
        i_6430 = cols.index(c_6430) if c_6430 else None
        i_6500 = cols.index(c_6500) if c_6500 else None
        area = _area_of(n)
        if c_ing is None or c_fac is None:
            raise ValueError(f'missing INGLABO/factor in {n}: cols tail {cols[-12:]}')
        agg['factor_var'] = c_fac
        agg['occ_code_var'] = c_occ
        i_ing = cols.index(c_ing); i_fac = cols.index(c_fac)
        i_oci = cols.index(c_oci) if c_oci else None
        i_occ = cols.index(c_occ) if c_occ else None
        for row in rdr:
            if not row or len(row) <= max(i_ing, i_fac):
                continue
            agg['n_rows'] += 1
            fac = _num(row[i_fac], delim)
            if fac is None or fac <= 0:
                continue
            oci = _num(row[i_oci], delim) if i_oci is not None else 1
            if oci is not None and oci != 1:
                continue
            agg['n_employed'] += 1
            agg['sum_fex_all'] += fac
            if i_occ is not None and i_occ < len(row):
                occ = (row[i_occ] or '').strip()
                if occ and occ not in ('.', ' '):
                    agg['occ_fex'][occ] += fac
            ing = _num(row[i_ing], delim)
            if ing is None:
                agg['n_inglabo_missing'] += 1
            elif ing > 0:
                agg['n_inglabo_pos'] += 1
                agg['sum_fex_inglabo_pos'] += fac
                agg['sum_fex_x_inglabo_pos'] += fac * ing
                agg['sum_fex_inglabo_nonneg'] += fac
                agg['sum_fex_x_inglabo_nonneg'] += fac * ing
            elif ing == 0:
                agg['n_inglabo_zero'] += 1
                agg['sum_fex_inglabo_nonneg'] += fac
            # employee wage P6500 over P6430 in {1,2,3}
            if i_6430 is not None and i_6500 is not None and len(row) > max(i_6430, i_6500):
                v6430 = _num(row[i_6430], delim)
                if v6430 in (1.0, 2.0, 3.0):
                    b = agg['emp'][area]
                    b['n_emp_rows'] += 1
                    b['emp_fex_total'] += fac
                    p6500 = _num(row[i_6500], delim)
                    if p6500 is not None:
                        b['n_emp_nonmissing'] += 1
                        if p6500 > 0:
                            b['n_emp_pos'] += 1
                            b['emp_fex_pos'] += fac
                            b['emp_fex_x_pos'] += fac * p6500
    return _finalize(agg)


if __name__ == '__main__':
    for p in sys.argv[1:]:
        r = parse_zip(p)
        print('===', p)
        print('  delim', r['delim'], 'factor', r['factor_var'], 'occ_var', r['occ_code_var'])
        print('  entries', r['entries'])
        print('  n_rows', r['n_rows'], 'n_employed', r['n_employed'],
              'employed_total', round(r['employed_total']))
        print('  inglabo pos/zero/missing', r['n_inglabo_pos'], r['n_inglabo_zero'], r['n_inglabo_missing'])
        print('  wmean_pos', r['wmean_inglabo_pos'], 'wmean_nonneg', r['wmean_inglabo_nonneg'])
        print('  n_occ_codes', len(r['occ_shares']))
