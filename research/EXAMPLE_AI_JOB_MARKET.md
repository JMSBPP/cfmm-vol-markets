From [ROOT]
Consider:

\[
	\begin{aligned}
		\eta_{L/K_{\text{AI}}} \equiv \frac{\Delta \ln L }{\Delta \ln K_{\text{AI}}}
	\end{aligned}
\]

Let \((A, \mathcal{N}) , (L, \mathcal{N})\) underlying markets with valuations in  common numeraire \(N\)

\[
	\begin{aligned}
	    s_{L/K_{\text{AI}}} \, (t)\, &\approx \, \frac{A}{L} \, (t) \, \\
		r_{s} (t) \, &= r_{A} \, (t) \, - \, r_{L} \, (t) \\
		\implies \\
		\sigma^{(S)} \, &\equiv \, \sigma^{(A)} \, +  \, \sigma^{(L)} \, - \, 2\cdot \text{Cov} \, (r_{A}, r_{L})
		
	\end{aligned}
\]

Assume (to be proved). The measurement hypothesis:

\[
	\begin{aligned}
		 s_{L/K_{\text{AI}}} \, (t) \, &= \, f (\eta_{L/K_{\text{AI}}} \, (t)) \, + \epsilon \, (t)
	\end{aligned}
\]

Let:

\[
	\begin{aligned}
		\overbrace{L \, (t)}^{\text{ERC-20}} = \sum_{j=1}^{n} \omega_j \, \overbrace{p_j^{(b \,(L))} \, (t)}^{\text{ERC-1155}}
	\end{aligned}
\]

where \(p_j^{(b)} \, (t)\) is the market value of some conditional token which conditional claim \(b\) expresses a labor related economic exposure \(b (L)\)

> Possible integration. Since JEV models return probabilities. One can use them the determine the collection \(\{(\omega_j , p^{(b (L))}_j)\}_{j=1}^{n}\)

conditional claim -(economically equivalent)-> binary option -(replicated via)-> tight bull call spread


\[
	\begin{aligned}
		p^{(b (L))} (t )\, &\equiv \, \frac{1}{(1 \, + \, r_f)^{T - t_0 \, + t}}\, \cdot \, \mathbb{P} \, (b (L); \, t) \\
		p^{\texttt{true} \, (b (L))} (t ) \, + p^{\texttt{false} \, (b (L))} (t ) = \frac{1}{(1 \, + \, r_f)^{T - t_0 \, + t}} \\
		\\
		\mathbb{Q}  \, (\texttt{true} \,b (L); \, t) = \frac{p^{\texttt{true} \, (b (L))} (t )}{DF}
	\end{aligned}
\]


