
- Brainstorm data problem



# PROBLEM

"*I am uncertain about the effects of **AI** on the **job-market** \( \sigma_K (\texttt{job market}/\texttt{ai})\)*"
and I have a objective/decision variable \(Z\) with some convex/conave relation with \(s_{j/a}\)

   \(Z\)
   
   |   
   | /\  --> \(D (Z, s_{j/a})\)
   |/  \
    ----- \(s_{j/a}\)

> \(j,a \) abbreviate for some index/variable of "job-market" and "ai" respectively

Consider some **well-defined** utility function:


\[
	\begin{aligned}
		U: (j,a) \mapsto \mathbb{F}
	\end{aligned}
\]

with level curve:
     j
   |   
   | (      ---->    \(s_{j/ a} \equiv \frac{\partial j \, U (j,a)}{\partial a \, U (j,a)}\)
   |  \ 
   |   --
   ------> a



Then given some time-window \(W\) we consider the statistical realized variace of \(s_{j/a}\) acros \(W\); \(\sigma_{\texttt{RV}} \, (W, s_{j,a})\)

\(Z\) is such that high uncertainty implies actual decisions deviate from the optimal path. Thus Z is better obtained if there is low variance/uncertainty or if there is a way to fix some \(s_{j/a}*\)

**In other words the agent is averse to uncertainty. Thus he demands hedge for uncertainty**

# SOLUTION


Suppose there exist tradable indexes/instruments for j and a. The agent then specifies some convex portafolio on j and a such that it hedges to some degree the effect of uncertainty over his decisions trajectories

- This portafolio can be some correlation portafolio
- Or some VarianceClaims

- But the idea is to provide an abstraction layer for variance markets of tradable instruments on top  of options marketing it as **uncertainty hedging markets**


## TODO:

- How well does statistical variance measures uncertainty ?
- What is the simplest portafolio ?
  - What metrics can be derived from it ?

FOR THE FIRST EXAMPLE: 
 What is the best tradable instrument that serves for a job market performance index that can be compared with some tradable AI instrument ?

# [task_1] 

- What are some candidates for \(D\), \(Z\) AND \(U\) backed by economic/finance theory. Present a summarized list of them fixing j to job market index meausred, sauy by unemployment and a to some ai tradable index or perhaps the anthropic stock performance.
	- Tell me which sources you used for finding them and wheter the idea is well defined here. Meaning wheter D is acataully expected to be convex, and, so on. This is validate the idea through the lens of economic-finance/behavioral finance
	
## [task_1][ANSWER]
#### [PERFECT_WORLD_SCENARIO](./PERFECT_WORLD_SCENARIO/)



