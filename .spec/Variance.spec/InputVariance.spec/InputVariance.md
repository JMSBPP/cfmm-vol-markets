
Let [\(W = (W_T, W_0)\)](@.spec/time/Window.spec/Window.md)

\[
	\begin{aligned}
		\sigma_K \, (\sigma_k, W) \, \equiv \, \sigma_k \, \mathbb{I}_{t:[W_0, W_T]}
	\end{aligned}
\]


Now, our goal is to define 
\[
	\begin{aligned}
		:: \, \sigma_K \, (\sigma_k, W) \, \mapsto \, \{i_k (0), i_k (1) , i_k(2), i_k (3)\}
	\end{aligned}
\]


> This intuitiviely connected as selecting poles on a control system as they can be regarded as independent directions on where the underlaying variance claim payoff will "move"


Now, let's start with a opinionated simple case. We have the full range

1.

\[
	\begin{aligned}
		\forall_{j:[0,3]} \, i_k(\Delta_i\, , \, j) \, \in \, [i_{\texttt{min}} (\Delta_i), i_{\texttt{max}} (\Delta_i)]
	\end{aligned}	
\]  (DONE)



2. Consider the following:

\[
	\begin{aligned}
		\iota_{\texttt{full-range}} \, (\Delta_i) = \lfloor \frac{\mid \, i_{\texttt{min}} (\Delta_i) \, - \,  i_{\texttt{max}} (\Delta_i)\, \mid}{\Delta_i} \rfloor
	\end{aligned}
\]  (DONE)


1. \(\iota^{\star} \, \leftarrow \, \iota_{\text{uniform}} = \frac{\iota_{\texttt{full-range}} \, (\Delta_i)}{4} \, \quad 1 < \iota^{\star} < \iota_{\texttt{full-range}} \, (\Delta_i) \) (DONE)

2. \(\iota\) is assigned to the width of the leg. (DONE)
3. 

\[
	\begin{aligned}
		        i_k(\Delta_i\, , \, j; \iota^{\star}) =  i_{\texttt{min}} (\Delta_i) \, + \, \Delta_i \, (j + 1)
	\end{aligned}
\]   (DONE)

4.\(\ell\, (i_k(\Delta_i\, , \, j), \iota \, (j)) \leftrightarrow \mathcal{r}_j\)   (DONE)


\[
	\begin{aligned} 
		\ell_{\mathcal{G}}\, (i_k(\Delta_i\, , \, j), \iota \, (j) , \theta_{\mathcal{G}}) \, &\equiv  \, \ell_{\mathcal{G}}\, (i_k(\Delta_i\, , \, j), \iota \, (j) , \xi) \\
		& \ell_{\mathcal{G}}\, (i_k(\Delta_i\, , \, j), \iota \, (j) , \xi) \, \equiv \, \frac{\xi^{(i_{\text{min}} \, (\Delta_i) \, - \, i_k(\Delta_i\, , \, j) )/\Delta_i}}{\Big (\frac{1\, - \, \xi^{\iota \, (j)}}{1\, - \, \xi}\Big)}
	\end{aligned}
\]
Use \(\xi_{\texttt{repl}} \, (\Delta_i) \, = \, 1.0001^{-\Delta_i/2} \), then:

\[
	\begin{aligned}
		\Delta_i' > \Delta_i \, \implies \xi_{\texttt{repl}} \, (\Delta_i') < \xi_{\texttt{repl}} \, (\Delta_i) \\
		\\
	     \forall_{\Delta_i : [1:500]} \quad 0.97531113 \, \leq \, \xi_{\texttt{repl}} \, (\Delta_i) \, \leq \, 1
	\end{aligned}
\]

\[
	\begin{aligned}
		\forall_{j:: [0:3]}\quad \, \mathcal{\omega}_j :: [1:127] \quad L \, (i_k(\Delta_i\, , \, j), \iota \, (j)) \,  = \, \omega_j \, \ell_{U}\, (i_k(\Delta_i\, , \, j), \iota \, (j)) \, N_{\sigma} \\
	\end{aligned}
\]


\[
	\begin{aligned}
		\ell_{U}\, (i_k(\Delta_i\, , \, j), \iota \, (j)) &=  \ell_{U}\, (\iota \, (j)) \\
		\\
		&= \frac{1}{\iota \, (j)}
	\end{aligned}
\]

Let \(L_{\mathcal{G}}\, (i_k(\Delta_i\, , \, j), \iota \, (j) , \xi) = \ell_{\mathcal{G}}\, (i_k(\Delta_i\, , \, j), \iota \, (j) , \xi) \, N_\sigma \)

On the region:

\[
	\begin{aligned}
		L_{\mathcal{G}}\, (i_k(\Delta_i\, , \, j), \iota \, (j) , \xi) \, = \, L \, (i_k(\Delta_i\, , \, j), \iota \, (j)) \\
		\\
		\implies \\
		\\
	    \omega_j \, \ell_{U}\, (i_k(\Delta_i\, , \, j), \iota \, (j)) \, N_{\sigma} = \ell_{\mathcal{G}}\, (i_k(\Delta_i\, , \, j), \iota \, (j) , \xi) \, N_\sigma \\
		\\
		\implies \\
		\\
		\omega_j = \frac{\ell_{\mathcal{G}}\, (i_k(\Delta_i\, , \, j), \iota \, (j) , \xi)}{\ell_{U}\, (i_k(\Delta_i\, , \, j), \iota \, (j))}
	\end{aligned}
\]


5. first two are puts, the other two are calls  (HERE)
6. All are longs (DONE )
7. what about risk partners ? (DONE)
   - represents a pointer to another leg ==> bounded(0,3)
   - One selection rule is setting the riskPartner on each actuator as it's own leg index. This is 
   a property of independence relative to (funding) (This is, the collateral is fully additive) across legs. Over a ensemble \(\mathcal{E}\) define \(M (\mathcal{E}) \mapsto \, \texttt{CollateralAmount}\) which is fully defined by each leg each 'riskPartner'
   
	   \[
		   \begin{aligned}
			   M_{\texttt{ind}} (\mathcal{E}) = \sum_{j=1}^{4} M (j)
		   \end{aligned}
	   \]
		
	Now. What combinations are even allowed if we are builidng variance payoffs. width zero are discarded by construction (These are loans/credits) and it follows intuitively since variance is a dispersion from a reference tick. Thus if there is no dispoersion. THere is no variance
	The log contract are long straddles
	
	Now, for two actuators: \((j,h)\) on the same ensemble. Let \(\mathcal{r} (j) = h\). Then \(\ell_j = \ell_h\) is a requirement and if all actuators polarity is long. Then the only riskPartner configurations are independent funding
   BUt risk partner is a property of options. We need to name it for the effect it has on variance payoff. It seems like on the actuator it plays as some a mapping from "baseExposure -> collateralRequirement". Then. collateralRequirement is related to margin and also to leverage
   
   Let's call it SolvencyDependency, now. From the perspective of actuator. An actuator has a reference to other actuators on which he builds solvency dependency and can only be one. Thus the argument that goes in the actuator is SolvencyAssociate
   
   - (7) riskPartner 2bits     10bits 
   - aggregates, joins legs w.r.t  margin, solvency
   - let the riskEngine recognize supported combinations

8. Compare this with an ATM Straddle {
   8.1 Build regular panoptict straddle
   8.2 Use cavalRe randomLib to generate a custom tick path 
   8.3 Compare with instrument formed
   8.4 see relation with realized variance
}

9. Track payoff over the path




smart-contract-dev {
    finish implementing Instrument.t.sol based on .spec/InputVariance.spec/InputVariance.md. ONLY 5  and
    For 5 tthere is alreayd an exixsting draft, howeever is not convincging as it does do code duplication
	We have floatToQ64x96 but is there a Q64x96toFloat ?
	We also need to evaluate mappings from all number representation in numereics. This is from 
}




researcher {
    status-quo of research for z_Convex_in_S
    parallel work on connecting to the elasticity work on S. Have we done log models for estimating elastcities
	research on EVM prediction market protocols . See the EXAMPLES_AI_JOB_MARKET intentions taht operate ideally on the same chain than panoptic, ideally not centralized meaning free smaert contract interaction and ability to build on top (like panoptic) {
		This work belongs to the research/ sub dir and is done on a diffferent worktree
	}	

   
}




