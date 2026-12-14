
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
		        i_k(\Delta_i\, , \, j; \iota^{\star}) =  i_{\texttt{min}} (\Delta_i) \, + \, \iota^{\star} \, (j + 1)
	\end{aligned}
\]   (DONE)

5.\(\ell\, (i_k(\Delta_i\, , \, j), \iota \, (j)) \leftrightarrow \mathcal{r}_j\)   (HERE)


\[
	\begin{aligned} 
		\ell_{\mathcal{G}}\, (i_k(\Delta_i\, , \, j), \iota \, (j) , \theta_{\mathcal{G}}) \, &\equiv  \, \ell_{\mathcal{G}}\, (i_k(\Delta_i\, , \, j), \iota \, (j) , \xi) \\
		& \ell_{\mathcal{G}}\, (i_k(\Delta_i\, , \, j), \iota \, (j) , \xi) \, \equiv \, \frac{\xi^{\, i_k(\Delta_i\, , \, j)}}{\Big (\frac{1\, - \, \xi^{\iota \, (j)}}{1\, - \, \xi}\Big)}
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
		\forall_{j:: [0:3]}\quad \, \mathcal{r}_j :: [1:127] \quad L \, (i_k(\Delta_i\, , \, j), \iota \, (j)) \,  = \, \mathcal{r}_j \, \ell_{U}\, (i_k(\Delta_i\, , \, j), \iota \, (j)) \, N_{\sigma} \\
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
	    \mathcal{r}_j \, \ell_{U}\, (i_k(\Delta_i\, , \, j), \iota \, (j)) \, N_{\sigma} = \ell_{\mathcal{G}}\, (i_k(\Delta_i\, , \, j), \iota \, (j) , \xi) \, N_\sigma \\
		\\
		\implies \\
		\\
		\mathcal{r}_j = \frac{\ell_{\mathcal{G}}\, (i_k(\Delta_i\, , \, j), \iota \, (j) , \xi)}{\ell_{U}\, (i_k(\Delta_i\, , \, j), \iota \, (j))}
	\end{aligned}
\]

Define: 
\[
	\begin{aligned}
		\omega^{\mathcal{G}}_j = \frac{r_j \, \ell_{U}\, (i_k(\Delta_i\, , \, j), \iota \, (j))}{\sum_h \, r_h \, \ell_{U}\, (i_k(\Delta_i\, , \, h), \iota \, (h))}
	\end{aligned}
\]

Then solve: 
\[
	\begin{aligned}
		\inf_{\mathcal{r}} \, \sum_{j=0}^{3} \, \Big ( \, \ell_{\mathcal{G}}\, (i_k(\Delta_i\, , \, j), \iota \, (j) , \xi)\, -  \, \omega^{\mathcal{G}}_j \, \Big) \\
		\text{s.t} \\ 
    	\\ 	
		\mathcal{r}_j :: [1:127]
	\end{aligned}
\]
Now:

> bunni-v2 to tick


Since this number falls heavily bet



6. first two are puts, the other two are calls
7. All are longs
8. what about risk partners ?
   - represents a pointer to another leg ==> bounded(0,3)
   - aggregates, joins legs w.r.t  margin, solvency
9. Compare this with an ATM Straddle

10. Track payoff over the path



