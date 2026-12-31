Let \(t_0\) be present calendar time.

# PROBLEM
Let \(t_0\) be present calendar time.

- agents are economically **short** uncertainty of variables that consistently vary their future income expectations {
      - uncertainty::Definition::
    	  "How much I can not confidently predict about the realization of \(X\) Under a subjective probability measure \(\mathbb{A}\); for some \(T > t_0\)"
  
  - Consider a uncertainty pseudo-measure; itself is a random accumulated variable (It has been shown that variance is not constant as assumed in some claim pricing models like blakc-scholes):
  
  \[
	  \begin{aligned}
		\sigma_{\texttt{rv}}^{X} \, (T) \, \equiv \, \sum_{t_0 < t_i \leq T} \Big ( \ln X_{t_i} \, - \, \ln X_{t_{i-1}} \Big )^{2}, \quad X > 0; \quad \sigma_{\texttt{rv}}^{X} \, (t_0) = 0
	  \end{aligned}
  \] ; rv is realized variance. It is computed from the observed path, so a contract can settle on it; its expectation is \(\sigma_K^{X}\) below
  
  - Consider present time uncertainty expectation
  
  \[
	  \begin{aligned}
		\sigma_{K}^{X} \, (T; t_0) \equiv \mathbb{E}^{\mathbb{A}} \, \Big [\sigma_{\texttt{rv}}^{X} \, (T) \mid t = t_0 \Big]
	  \end{aligned}
  \]; special case when \(\mathbb{A} \leftarrow \mathbb{Q}\) on which
	\(\sigma_{K}^{X} \, (T; t_0) =  \sigma_{\texttt{iv}}^{X} \, (T; t_0)\) iv is implied variance
	
    Consider a wealth stochastic process \(W\) such that:
	\[
		\begin{aligned}
			D_{\mathbb{E}^{\mathbb{A}} \, \Big [W_T \mid t = t_0 \Big ]} \,\Big (\sigma_{\texttt{rv}}^{X} \, (T) \Big) \, <\,  0
		\end{aligned}
	\] ; a.k.a  **monotone decreasing**
} ===============>

**exists** hedging demand for uncertainty 
	{
	- agents are willing to long a contingent claim monotone increasing on uncertainty ( i.e monotone increasing on realized variance )
   
   - This is realized via streaming portions of their wealth \(\gamma^{W}_t \) to exposure on the portafolio that replicates such claim payoff  \(\pi_{\sigma}\) from \(t \leftarrow t_0\) to \(t \leftarrow T\)	
		\[
			\begin{aligned}
			W_T^{H (\sigma)} = \, W_T	\, - \, \int_{t_0}^{T} \, \gamma^{W}_t \, \pi_{\sigma} \, (T\, ;\, t) \, \Delta \,t 
			\end{aligned}
		\]
		where \(\pi_{\sigma}\) is such that:
		\[
			\begin{aligned}
				D_{\pi_{\sigma}} \, \Big ( \sigma_{\texttt{rv}}^{X} \, (T) \, \Big) \, > \, 0
    		\end{aligned}
		\]; a.k.a monotone increasing
		Then :
		\[
			\begin{aligned}
				\mathbb{E}^{\mathbb{A}}\, \Big [W_T^{H (\sigma)} \mid t = t_0 \Big] \, &= \, \mathbb{E}^{\mathbb{A}} \, \Big [ W_T \mid t = t_0 \Big] - \, \mathbb{E}^{\mathbb{A}}\, \Big [\int_{t_0}^{T} \, \gamma^{W}_t \, \pi_{\sigma} \, (T\, ;\, t) \, \Delta \,t \mid t = t_0 \Big ]
			\end{aligned}
		\]
		and:
		\[
			\begin{aligned}
			\forall_{\sigma^{X}} \quad 	 D_{\pi_{\sigma}} \, \Big ( \sigma_{\texttt{rv}}^{X} \, (T) \, \Big) =  \, \Big |  D_{\mathbb{E}^{\mathbb{A}} \, \Big [W_T \mid t = t_0 \Big ]} \,\Big (\sigma_{\texttt{rv}}^{X} \, (T) \Big) \Big | \, \implies \,   D_{\mathbb{E}^{\mathbb{A}} \, \Big [W_T^{H(\sigma)} \mid t = t_0 \Big ]} \,\Big (\sigma_{\texttt{rv}}^{X} \, (T) \Big) \, =\, 0 
			\end{aligned}
		\]
}

## EXAMPLE
"*I am **uncertain** about the effects of **AI** on the **job-market** \( \sigma_K (\texttt{job market}/\texttt{ai})\)* and this uncertainty has a negative effect on decisions that affect negatively my expected future wealth"

Consider the "labor/AI substitution rate" \(s_{L/K_{\text{AI}}} > 0\): the rate at which AI capital replaces labor at the margin (the MRS). It is **not** the elasticity \(\eta_{L/K_{\text{AI}}} = \Delta \ln L / \Delta \ln K_{\text{AI}}\), which can be negative and explodes when \(\Delta \ln K_{\text{AI}} \approx 0\)
 TODO:
- Is it random ?
 - Is it mean reverting ?
-  Is it exogenous ? to what ? 
Let \(\mathcal{F}\) be the family of firms that re-optimize their inputs \(x\) (labor against AI) when \(s_{L/K_{\text{AI}}}\) moves. Taking \(s_{L/K_{\text{AI}}}\) as given, their profit is a maximum of functions affine in it, hence **convex**. Separately, wages \(W\) are assumed convex. This can be intuitively reasoned as ai token usage can be thought as less expensive than labor

\[
	\begin{aligned}
		\pi_{\mathcal{F}} \, (\, s_{L/K_{\text{AI}}} \, )\, &\equiv \, \max_{x} \, \Big \{ A(x) \, + \, s_{L/K_{\text{AI}}} \, B(x) \Big \}; \quad D^{2} \, \pi_{\mathcal{F}} \, (s_{L/K_{\text{AI}}}) \, \geq \, 0 \\
		\\
		W &= W \, (s_{L/K_{\text{AI}}}); \quad D^{2} \, W \, (s_{L/K_{\text{AI}}}) \, > \, 0
	\end{aligned}
\]

> Convexity on wages follows intuitively on the region where labor productivity shocks grows less than unemployment due to ai diffusion. This would push nominal wages down via subsitution effect and then if prices are held constant real wage decreases. Thus making the wage share on income decrease 
By the envelope theorem \(D \, \pi_{\mathcal{F}} (s) = B(x^{*}(s))\), and by Jensen's inequality \(\mathbb{E}[\pi_{\mathcal{F}}(s)] \geq \pi_{\mathcal{F}}(\mathbb{E}[s])\): these firms gain from variance in \(s_{L/K_{\text{AI}}}\), in the sense \(D_{\mathbb{E}^{\mathbb{F}} [ \pi_{\mathcal{F}} ]} \, \Big ( \sigma_{\texttt{rv}}^{(s_{L/K_{\text{AI}}})} \, (T) \, \Big) \, \geq \, 0 \). A firm that cannot adjust is neutral

> workers are the most natural counterparty with a concave payoff. Since \(W\) is convex, this needs enough risk aversion: \(\mathbb{E}[u(W)]\) must fall with variance. This is an untested assumption
 
Then a linear contract (e.g a swap ) with :

- fixed expiration \(T > t_0\)

- input variance strike fixed leg:

\[
	\begin{aligned}
		\forall_{t :: [t_0: T]}\quad \sigma_K^{(s_{L/K_{\text{AI}}})} (T) \equiv \sigma_k \, \mathbb{I}_{t < T}
	\end{aligned}	
\] 

- floating realized variance leg \(\sigma_{\texttt{rv}}^{(s_{L/K_{\text{AI}}})} \, (T)\)

- Base nominal exposure/ vega exposure \(N_{\sigma}\)

\[
	\begin{aligned}
		\pi_{\sigma} \, \bigg (\sigma_K, T; N_{\sigma} \bigg) \, &\equiv \, N_{\sigma} \, \cdot \Big (\sigma_{\texttt{rv}}^{(s_{L/K_{\text{AI}}})} \, (T) \, - \, \sigma_K^{(s_{L/K_{\text{AI}}})} (T)\Big )
	\end{aligned}
\]

This contract pays \(N_{\sigma}\) for each point on which  realized variance differs from a fixed input variance strike. 

## FINAL NOTE
- Longing this contract hedge workers and shorting it hedge firms
- replication as shown later is done via options
- Counterintuitively pricing variance swaps has been shown to be simpler than other contracts
- The idea is abstracting away replication and make variance be the base underlying. The system must abstract away option replication and greeks hedging and allow make conposite contracts on top of variance, allowingto express more complex, creative uncertainty shaped concerns, say correlation contracts, covariance contracts, etc 



