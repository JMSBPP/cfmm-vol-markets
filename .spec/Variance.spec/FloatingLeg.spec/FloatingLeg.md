The current problem is that realized variance is unique per position. This is; what starts an oracle is not the initialization of a pool as it is currently done BUT the initialization of a position. 

However care must be taken with respect to the notion that there is a ground truth realized variance and actually having "multiple" realized variances can complexify no-arbitrage conditions. 

Then from the ground truth realized variance being tracked, given an input variance we create a new realzied variacne type instance that starts from zero and must have deterministic relationship with the global realized variance, We also need ot consider when the periodicity is different.

Let \(W = (W_T, W_0) ; W_0 < W_T\) and  \(\sigma_{\texttt{rv}} \, (i , W)\) be the current global tick realized volatility.

[Algebra](./node_modules/@cryptoalgebra/volatility-oracle-plugin/...) fixes the window length
\(W_T - W_0 \leftarrow W_{\text{day}} = 86400 and slides \(W_T\) with time; time is in seconds.

The mean actually deployed is the rolling trailing-\(W_{\text{day}}\) mean at each instant.
\[
	i_\mu(t) \;=\; \Big\lfloor \frac{1}{W_{\text{day}}} \sum_{s = t - W_{\text{day}} + 1}^{t} i(s) \Big\rfloor
\]
Consider
\[
	\begin{aligned}
		W' = (W_T, W_1) ;\quad  W =  (W_T, W_0) ;\,  W_1 > W_0 
	\end{aligned}
\]	
such that \(\sigma_K \, (\sigma_k,  W')\) . We are interested on:

\[
	\begin{aligned}
		\sigma_{\texttt{rv}} \, (i , W'; \sigma_K \, (\sigma_k,  W')\, )\, :: \,\Big (\sigma_{\texttt{rv}} \, (i , W), \sigma_K \, (\sigma_k,  W')\Big) \, \mapsto \, \sigma_{\texttt{rv}} \, (i , W')
	\end{aligned}
\]


Recall:

\[
	\begin{aligned}
		\sigma_{\texttt{rv}}\,(i, W ) &\equiv \frac{1}{W_T - W_0}\sum_{t=W_0+1}^{W_T}\big(i \, (t)-i_\mu(t) \big)^{2} \\
		& \implies    \\
		\\
	    &= \, \frac{1}{W_T - W_0}\Big (\sum_{t=W_0+1}^{W_1} \big(i \, (t)-i_\mu(t) \big)^{2} \, + \,\sum_{t=W_1+1}^{W_T} \,  \big(i \, (t)-i_\mu(t) \big)^{2} \Big ) \\
		\\
		& \implies    \\
		\\
		(W_T - W_0)\,\sigma_{\texttt{rv}}\,(i, W ) &= \, (W_1 - W_0)\,\sigma_{\texttt{rv}}\,\big(i, (W_1, W_0) \big) \, + \, (W_T - W_1)\,\sigma_{\texttt{rv}}\,(i, W' )
	\end{aligned}
\]


Solving for the target:

> TODO: This needs to be revised, from now the reference is the global realized variance
\[
	\sigma_{\texttt{rv}}\,(i, W') \;=\; \frac{(W_T - W_0)\,\sigma_{\texttt{rv}}\,(i, W) \;-\; \sum_{t=W_0+1}^{W_1}\big(i(t)-i_\mu(t)\big)^{2}}{W_T - W_1}
\]

The map \(\big(\sigma_{\texttt{rv}}\,(i, W),\, \sigma_K\,(\sigma_k, W')\big) \mapsto \sigma_{\texttt{rv}}\,(i, W')\)  needs the prefix sum \(\sum_{t=W_0+1}^{W_1}\big(i(t)-i_\mu(t)\big)^{2}\), 

The instance starting at zero at position init \(W_1\) is
\[
	\sigma_{\texttt{rv}}\,\big(i, (t, W_1)\big) \;=\; \frac{1}{t - W_1}\sum_{s=W_1+1}^{t}\big(i(s)-i_\mu(s)\big)^{2},
\

## PROOF STATUS

- **Pending proof (unverified LaTeX):** G1 half-open split additivity, G2 re-basing under-determination / CGL impossibility, G3 truncation bounds — see [FloatingLegProofRequest.md](FloatingLegProofRequest.md). Aristotle rejected Lean projects (run `0a6fc409`, Lean support suspended). Plank citations deferred until proved.

## BLOCKERS

- Implementation of the SD59x18
- Implementation of \(\sigma_{\texttt{rv}}\,(i, W')\)




