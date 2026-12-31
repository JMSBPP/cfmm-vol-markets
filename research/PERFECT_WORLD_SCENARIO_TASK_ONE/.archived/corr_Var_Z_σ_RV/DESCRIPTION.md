REQUIREMENTS: 
- /brainstorm [PERFECT_WORLD_SCENARIO] -> PERFECT_WORLD_SCENARIO/LAWS.bend


> TODO: This has the structure to be better put as a toml file
[PERFECT_WORLD_SCENARIO] {
	assumptions: [
		 - Instrument existence and oracle availability are **lifted**
		 - Design for the ideal instrument that best tracks the underlying macro variable
   ],
   types: [
	   - Let \(D (Z \mid s_{j/a})\) be the conditional distribution of \(Z\)  on \(s_{j/a}\)
	   - \(Z\) is some admissible **optimization target** plugable on \(D\)
	   - Let \(U_{j,a}\) be the firm's production function over labor $j$ and AI capital $a$
	   - \(s_{j/a}\) is the capital-labor substitution elasticity
   ],
}   


[TASK_ONE](X : PERFECT_WORLD_SCENARIO) {
	X.types <- {
		- \(U \leftarrow u\); where \(u\) is the [Acemoglu & Restrepo (2022), *Tasks, Automation, and the Rise in U.S. Wage Inequality*, Econometrica 90(5), 1973–2016](https://doi.org/10.3982/ECTA19815) task model;
		- \(Z\) ITERATE OVER {
              | Firm profit $\Pi$          | ✅ envelope theorem | Standard micro          |
              | Worker lifetime income     | ✅ near $s^*$       | Kambourov & Manovskii 2009 |
		  }
	   - \(j\) ITERATE OVER (per \(Z\)) {
		   - \(Z \leftarrow \Pi\)                          : \(\frac{W}{P} \mid \frac{W}{Y}\)  -- real wage | labour share
		   - \(Z \leftarrow \mathbb{E}[\int^T W(t)\,dt]\) : \((1 - \frac{L}{N}) \mid \frac{W}{P}\) -- unemployment rate | real wage
	   }
	   - \(a\) ITERATE OVER (per \(Z\)) {
		   - \(Z \leftarrow \Pi\)                          : \(\frac{K_{\texttt{ai}}}{L} \mid \frac{K_{\texttt{ai}}}{K} \mid \frac{I_{\texttt{ai}}}{I}\)
		   - \(Z \leftarrow \mathbb{E}[\int^T W(t)\,dt]\) : \(\text{AEI}(t) = \sum_k \omega_k(t) \cdot p_k^{\texttt{auto}}(t)\);\; \text{tradable proxy: } \frac{I_{\texttt{ai}}}{I}
	   } 
    },
	output_description: {
		A: "Simulated paths of $Z$ — show that $\text{Var}(Z)$ rises with $\sigma_{\text{RV}}(s_{j/a})$, qualitatively validating the hedging demand",
		B: "A variance swap fair value — price the VarianceClaim on $s_{j/a}$ under the model; show it's non-trivial (i.e. $> 0$ and sensitive to AR task-model parameters)",
		C: "A correlation portfolio weight — derive the optimal portfolio allocation on $j$ and $a$ instruments that minimizes $\text{Var}(Z)$"
	},
	ENV {
		type: Static | DifferencedData | LeadingIndicator | CommonFactor | FDL | HECK | GECK;
		output_type: A | B | C;
		params: {
			    \(Z\)         : {Profit | WorkerLifetimeIncome}
                \(j\)     : {LaborIncomeClaim | EmploymentRateFutures}
                \(a\)     : AiOutputContributionClaim
        }
	},	
	MODEL (env :ENV, window: Window) {
			kernel: \[
				\begin{aligned}
					dZ &= i_{\mu}(W) \cdot Z\,dt + \sqrt{\sigma_{\texttt{local}}(s_{j/a})}\,Z\,dW_1 \\\
					d\sigma_{\texttt{local}} &= \sigma_{\texttt{local}}^{(\mu)}\bigl(\overline{\sigma_{\texttt{local}}} - \sigma_{\texttt{local}}\bigr)\,dt + \sigma_{\sigma_{\texttt{local}}}\sqrt{\sigma_{\texttt{local}}}\,dW_2
				\end{aligned}
			\]
   			params: env.params 
			lag: window, -- len := lag order K (FDL | HECK | GECK | CommonFactor)
			             -- idx := lead k     (LeadingIndicator)
			             -- N/A               (Static | DifferencedData)
			dynamics: SWEEP { \(\sigma_{\texttt{local}}^{(\mu)},\; \overline{\sigma_{\texttt{local}}},\; \sigma_{\sigma_{\texttt{local}}}\) }
   }; 
   RUN (MODEL (env: ENV, window: Window)) -> OUTPUT (env.output_type) {
	   model_type: env.type;
	   output_type: env.output_type;
	   res: {
		   -- tagged by env.output_type
		   output: OutputA { paths    : Array(M, Array(W, Z));
		                     var_Z    : Array(W, Float);
		                     sigma_rv : Array(W, Float) }
		          | OutputB { var_swap_value : Float;
		                      sensitivity    : Array(Float) }
		          | OutputC { weights : Array(Float);
		                      min_var : Float };
		   -- model fit statistics, always present, content depends on env.type
		   fit: {
			   R2  : Float;
			   AIC : Float;
			   BIC : Float;
			   -- env.type extras:
			   -- GECK | HECK  -> { alpha: Float, coint_rank: Nat }
			   -- FDL          -> { beta_profile: Array(K, Float) }
			   -- LeadingInd   -> { lead_k: Nat, cross_corr: Float }
			   -- CommonFactor -> { loadings: Array(Float) }
			   -- Static       -> {}
		   }
	   }
   }
   
   Data {
	   source      : Both;   -- Synthetic + Empirical sub-runs per iteration
	   persistence : JSON;   -- one JSON file per (Z, j, a, env.type) combination
	   periodicity : Monthly;          -- Δt = 1 month; annual series interpolated to monthly
	   window      : 10yr = 120;       -- W = 120 observations (WindowV2.len = 120)
	   selection: {
		   $Z \leftarrow  \Pi$:
			   - $j$ : \(\frac{W}{P} \mid \frac{W}{Y}\)
			   - $a$ : \(\frac{K_{\texttt{ai}}}{L} \mid \frac{K_{\texttt{ai}}}{K} \mid \frac{I_{\texttt{ai}}}{I}\)
		   $Z \leftarrow \mathbb{E} [\int^{T} W\, (t)\, dt]$ :
				- $j$: \((1 - \frac{L}{N}) \mid \frac{W}{P} \)
				- $a$: \(\text{AEI}(t) = \sum_k \omega_k(t) \cdot p_k^{\texttt{auto}}(t)\)
				        where \(\omega_k\) = employment share in occupation \(k\),
				              \(p_k^{\texttt{auto}}\) = probability occupation \(k\) is automated;
				        tradable proxy: \(a = \frac{I_{\texttt{ai}}}{I}\)
	   },
   refs: [
	   "Shiller, R. (1993). Macro Markets. Oxford University Press.",
	   "Acemoglu, D. & Restrepo, P. (2018). The Race Between Man and Machine. AER.",
	   "Acemoglu, D. & Restrepo, P. (2022). Tasks, Automation, and the Rise in US Wage Inequality. Econometrica.",
	   "Dixit, A. & Pindyck, R. (1994). Investment under Uncertainty. Princeton University Press.",
	   "Kambourov, G. & Manovskii, I. (2009). Occupational Specificity of Human Capital. IER.",
	   DataSources: {
		   j_wage_share  : { name: "ILO Mean Nominal Wages",          url: "https://ilostat.ilo.org",   cadence: Monthly,  coverage: Global,  license: CC-BY, series_id: "EAR_INEE_SEX_ECO_CUR_NB_A", transform: "log" },
		   j_labour_share: { name: "ILO Labour Share of GDP",         url: "https://ilostat.ilo.org",   cadence: Annual,   coverage: Global,  license: CC-BY, series_id: "LAP_2GDP_NOC_RT_A",          transform: "interpolate_monthly" },
		   j_unemployment: { name: "ILO Unemployment Rate",           url: "https://ilostat.ilo.org",   cadence: Monthly,  coverage: Global,  license: CC-BY, series_id: "UNE_DEAP_SEX_AGE_EDU_RT_A",  transform: "none" },
		   a_K_ai_L      : { name: "AI Capital per Worker (national accounts)", url: "https://stats.oecd.org", cadence: Annual, coverage: OECD, license: CC-BY, series_id: "TBD", transform: "interpolate_monthly" },
		   a_I_ai_I      : { name: "AI Investment Share",             url: "https://stats.oecd.org",   cadence: Quarterly, coverage: OECD, license: CC-BY, series_id: "TBD",                        transform: "interpolate_monthly" },
		   a_AEI         : { name: "Automation Exposure Index",       url: "https://economics.mit.edu/acemoglu", cadence: Annual, coverage: Global, license: Research, series_id: "TBD",         transform: "interpolate_monthly" }
	   }
   ],
   location: research/PERFECT_WORLD_SCENARIO_TASK_ONE/;
   PERFECT_WORLD_SCENARIO_TASK_ONE/
	   data/
	   notebooks/
	   summary.md
}
