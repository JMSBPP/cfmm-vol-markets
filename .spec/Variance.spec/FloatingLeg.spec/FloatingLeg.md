The current problem is that realized variance is unique per position. This is what starts an oracle is not the initializationb of a pool as it is currently done BUT the initialization of a position. However it is true that there is a ground truth realized variance and actually ahving "multiple" realized vairances can complexify no-arbitrage conditions. Then from the ground truth realized variance being tracked, given an input variance we create a new realzied variacne type instance taht starts from zero and must have deterministic relationship with the global realized variance, WE also need ot consider when the periodicity is different.

Let \(W = (W_T, W_0) ; W_0 < W_T\) and  \(\sigma_{\texttt{rv}} \, (i , W)\) be the current global tick realized volatility.

[Algebra](./node_modules/@cryptoalgebra/volatility-oracle-plugin/...) fixes the window length \(W_T - W_0 \leftarrow W_{\text{day}} = 86400\) s and slides \(W_T\) with time; time is in seconds, event-count is ignored here. The mean actually deployed is the rolling trailing-\(W_{\text{day}}\) mean at each instant, not a value frozen at \(W_T\):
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

The split is exact because \(i_\mu\) depends on the timepoint \(t\), not on the window \(W\): the summand is window-independent. Deployed divisor: \(W_{\text{day}}\) when mature, \(\max(1, \mathrm{age}-1)\) during warm-up (no Bessel correction).

Solving the recall identity for the target:
\[
	\sigma_{\texttt{rv}}\,(i, W') \;=\; \frac{(W_T - W_0)\,\sigma_{\texttt{rv}}\,(i, W) \;-\; \sum_{t=W_0+1}^{W_1}\big(i(t)-i_\mu(t)\big)^{2}}{W_T - W_1}
\]
so the map \(\big(\sigma_{\texttt{rv}}\,(i, W),\, \sigma_K\,(\sigma_k, W')\big) \mapsto \sigma_{\texttt{rv}}\,(i, W')\) is under-determined from the scalar pair: it needs the prefix sum \(\sum_{t=W_0+1}^{W_1}\big(i(t)-i_\mu(t)\big)^{2}\), i.e. \((W_1 - W_0)\,\sigma_{\texttt{rv}}\,\big(i, (W_1, W_0)\big)\), which \(\sigma_{\texttt{rv}}\,(i, W)\) does not retain. The instance starting at zero at position init \(W_1\) is
\[
	\sigma_{\texttt{rv}}\,\big(i, (t, W_1)\big) \;=\; \frac{1}{t - W_1}\sum_{s=W_1+1}^{t}\big(i(s)-i_\mu(s)\big)^{2},
\]
deterministically linked to the global one through the shared summands. On-chain the identities hold only up to bounded truncation (floored \(i_\mu\), floored range sums, divide-before-multiply interpolation); per Q2(a) no new snapshots are stored at \(W_1\), so the map is an approximation with error bounds. Re-basing to a \emph{different} mean convention is exactly impossible from oracle state: \(\sum i^2\) is unrecoverable because the cross-moment \(\sum i(t)\,i_\mu(t)\) is not stored, so exact Chan–Golub–LeVeque transport is out of reach.

