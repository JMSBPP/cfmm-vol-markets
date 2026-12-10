# Ray — angstrom RayMathLib port

Reference: `test/integrations/languages/plank/numerics/reference/RayMathLib.sol`
(vendored from `.tmp/angstrom/contracts/src/libraries/RayMathLib.sol`, SorellaLabs/angstrom, MIT).
Behavior source: `.spec/numerics.spec/RAY.spec/*.btt`.
Implementation: `src/utils/numerics/RAY.plk`. Independent port — no knowledge of WAD/UD60x18.

## Carrier

$$\mathrm{Ray} = \mathtt{u256}, \qquad \mathrm{RAY} = 10^{27}, \qquad \mathrm{RAY2} = 10^{54}$$

Values are semantic rays ($x$ represents $x / \mathrm{RAY}$); the type alias is
transparent at the EVM level.

## Constants

### `BASE_RAY() -> Ray`, `RAY_2() -> Ray`

$$\mathrm{BASE\_RAY}() = 10^{27}, \qquad \mathrm{RAY\_2}() = 10^{54} = \mathrm{RAY}^2$$

## Operations

### `mulRayDown(x: Ray, y: Ray) -> Ray`

$$
\begin{aligned}
\mathrm{mulRayDown}(x, y) &= \left\lfloor \frac{x \cdot y}{\mathrm{RAY}} \right\rfloor \\
&\text{reverts iff } x \cdot y \ge 2^{256}
\end{aligned}
$$

Reference: `x * y / RAY` with Solidity 0.8 checked multiply (panic `0x11`).

### `mulRayUp(x: Ray, y: Ray) -> Ray`

$$
\begin{aligned}
\mathrm{mulRayUp}(x, y) &= \left\lceil \frac{x \cdot y}{\mathrm{RAY}} \right\rceil \\
&\text{reverts iff } x \cdot y \ge 2^{256}
\end{aligned}
$$

Reference: solady `mulDivUp(x, y, RAY)` **as vendored in `lib/solady`** — checked
256-bit multiply, then ceil-div (`div + (mod > 0)`). In this solady version the
512-bit intermediate variant is `fullMulDivUp`, NOT `mulDivUp`.

### `divRayDown(x: Ray, y: Ray) -> Ray`

$$
\begin{aligned}
\mathrm{divRayDown}(x, y) &= \left\lfloor \frac{x \cdot \mathrm{RAY}}{y} \right\rfloor \\
&\text{reverts iff } x \cdot \mathrm{RAY} \ge 2^{256} \text{ or } y = 0
\end{aligned}
$$

Reference: `x * RAY / y` — checked multiply (panic `0x11`), div-by-zero panic `0x12`.

### `divRayUp(x: Ray, y: Ray) -> Ray`

$$
\begin{aligned}
\mathrm{divRayUp}(x, y) &= \left\lceil \frac{x \cdot \mathrm{RAY}}{y} \right\rceil \\
&\text{reverts iff } x \cdot \mathrm{RAY} \ge 2^{256} \text{ or } y = 0
\end{aligned}
$$

Reference: solady `mulDivUp(x, RAY, y)` (vendored) — checked multiply, ceil-div,
revert on `y = 0`.

### `invRayUnchecked(x: Ray) -> Ray`

$$
\mathrm{invRayUnchecked}(x) =
\begin{cases}
\left\lfloor \mathrm{RAY2} / x \right\rfloor & x \ne 0 \\
0 & x = 0 \quad \text{(EVM \texttt{div} semantics, total)}
\end{cases}
$$

Reference: assembly `div(RAY_2, x)` — never reverts.

## Laws

$$
\begin{aligned}
&\mathrm{mulRayDown}(x, y) \le \mathrm{mulRayUp}(x, y) \le \mathrm{mulRayDown}(x, y) + 1 \\
&\mathrm{mulRayDown}(x, \mathrm{RAY}) = x \quad (x \cdot \mathrm{RAY} < 2^{256}) \\
&\mathrm{divRayDown}(x, \mathrm{RAY}) = x \quad (x \cdot \mathrm{RAY} < 2^{256}) \\
&\mathrm{invRayUnchecked}(\mathrm{RAY}) = \mathrm{RAY} \\
&\mathrm{divRayUp}(x, y) - \mathrm{divRayDown}(x, y) \in \{0, 1\}
\end{aligned}
$$

## Verification

- BTT per define: `.spec/numerics.spec/RAY.spec/*.btt` → Bulloak suites in `test/typecheck/numerics/`.
- Differential fuzz vs the Solidity reference: `test/integrations/languages/plank/numerics/RayMathLib.differential.t.sol`.
  Parity = equal results AND both-reverted on overflow (revert data need not match).