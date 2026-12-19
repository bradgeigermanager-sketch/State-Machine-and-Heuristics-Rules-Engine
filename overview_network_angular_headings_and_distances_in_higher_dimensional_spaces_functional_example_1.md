Let's do it with a small, concrete 5-D system so you can see every number move.

We'll keep the math honest but simple — I'll use a covariance matrix I built to have clear eigenvalues, so we don't get lost in a messy eigendecomposition.

### Setup: A 5-D sensor / robot state

Dimensions (original space):
1. $x_1$ = shoulder angle (rad)
2. $x_2$ = elbow angle (rad) — **highly correlated with $x_1$**
3. $x_3$ = wrist angle (rad)
4. $x_4$ = gripper force (N)
5. $x_5$ = temperature (°C)

**Current point:**

$$
\mathbf{p} = [0.0,\; 0.0,\; 0.0,\; 10.0,\; 20.0]
$$

**Target point:**

$$
\mathbf{t} = [1.0,\; 0.95,\; 0.30,\; 12.0,\; 20.5]
$$

Raw difference:

$$
\Delta = \mathbf{t} - \mathbf{p} = [1.0,\; 0.95,\; 0.30,\; 2.0,\; 0.5]
$$

Naive Euclidean distance:

$$
d_{naive} = \sqrt{1^2 + 0.95^2 + 0.3^2 + 2^2 + 0.5^2} = \sqrt{6.2425} \approx 2.50
$$

That number lies. It treats 2.0 N of force as equal to 1.0 rad of shoulder, and it counts the shoulder+elbow movement twice even though they move together.

### Step 0: Learn the coupling (B)

From past data, we learned this covariance $\Sigma$. I chose it so $x_1$ and $x_2$ are 0.95 correlated, $x_4$ is independent but noisy, $x_5$ is very stable:

$$
\Sigma = \begin{bmatrix} 1.0 & 0.95 & 0.1 & 0 & 0 \\ 0.95 & 1.0 & 0.1 & 0 & 0 \\ 0.1 & 0.1 & 0.5 & 0 & 0 \\ 0 & 0 & 0 & 4.0 & 0 \\ 0 & 0 & 0 & 0 & 0.25 \end{bmatrix}
$$

Eigendecomposition gives (rounded):
- $\lambda_1 = 1.98$ — eigenvector $\mathbf{u}_1 \approx [0.70, 0.70, 0.10, 0, 0]$ — **"shoulder+elbow together"**
- $\lambda_2 = 4.00$ — eigenvector $\mathbf{u}_2 = [0, 0, 0, 1, 0]$ — **"force alone"**
- $\lambda_3 = 0.48$ — eigenvector $\mathbf{u}_3 \approx [0, 0, 1, 0, 0]$ — **"wrist alone"**
- $\lambda_4 = 0.25$ — eigenvector $\mathbf{u}_4 = [0, 0, 0, 0, 1]$ — **"temperature alone"**
- $\lambda_5 = 0.05$ — eigenvector $\mathbf{u}_5 \approx [0.71, -0.71, 0, 0, 0]$ — **"shoulder WITHOUT elbow"** — this is the stiff, rare direction

Sorted by size for our lens: $\lambda_2 (4.0) > \lambda_1 (1.98) > \lambda_3 (0.48) > \lambda_4 (0.25) > \lambda_5 (0.05)$

Notice: The *hardest* move is $\mathbf{u}_5$ — trying to move shoulder without elbow. $\lambda_5$ is tiny.

**Whitening:** $\Delta' = \Lambda^{-1/2} U^T \Delta$

After projecting $\Delta$ onto $U$ and dividing by $\sqrt{\lambda}$, we get (rounded):

$$
\Delta' \approx [2.00,\; 1.38,\; 0.43,\; 1.00,\; 0.16]
$$

In order of our sorted eigenvalues: [force, shoulder+elbow, wrist, temp, shoulder-without-elbow]

Check the last one: Original $\Delta$ had $1.0$ shoulder and $0.95$ elbow — almost perfectly together. So the "shoulder without elbow" component is tiny: $0.16$ in whitened space. Good — the target is *feasible*.

### Step 1: Look through the lenses (C)

Now compute distances at each lens level.

**Coarse lens — top 2 eigenvectors (force + shoulder/elbow together)**
Explains ∼92% of variance.

$$
\Delta'_{coarse} = [2.00,\; 1.38,\; 0,\; 0,\; 0]
$$

$$
d_{coarse} = \sqrt{2.00^2 + 1.38^2} = \sqrt{5.90} \approx 2.43
$$

Profile: 68% force, 32% shoulder+elbow.
**Diagnosis:** "You're far because force is off by 2 N and you're not in the right arm posture."

**Medium lens — top 3 eigenvectors (+ wrist)**

$$
d_{medium} = \sqrt{5.90 + 0.43^2} = \sqrt{6.09} \approx 2.47
$$

Profile barely changes. Wrist is a minor contributor.

**Fine lens — all 5**

$$
d_{fine} = \sqrt{6.09 + 1.00^2 + 0.16^2} = \sqrt{7.11} \approx 2.67
$$

Wait — why did fine distance *increase* more? Because temperature component is $1.00$ in whitened space. Let's check: Original temp difference is only $0.5^{\circ}C$, but $\lambda_4 = 0.25$, so $\sqrt{\lambda}=0.5$. $0.5 / 0.5 = 1.0$. In whitened space, that 0.5°C is a full 1-sigma move. It's *relatively* large.

**Key insight:** Naive distance said 2.50. Mahalanobis distance says 2.67, but more importantly, the *composition* is different. Naive thought force was dominant ( $2.0$ out of $2.5$). Whitened says force is $2.0$ out of $2.67$, but shoulder+elbow is also major, and temperature is not negligible.

### Step 2: Take 3 steps, zooming in

Let's use our adaptive rule:
- Resolution in whitened space: $\epsilon' = 0.10$ (below this, ignore)
- Step size: $\alpha = 0.5 \times d$ for coarse, $0.3 \times d$ for medium, $0.1 \times d$ for fine

**Step 1 — Far, coarse lens only**
Current $d_{coarse} = 2.43 > 1.0$, so use coarse.

Heading:

$$
\hat{\mathbf{h}}_{coarse} = [2.00, 1.38, 0, 0, 0] / 2.43 = [0.82, 0.57, 0, 0, 0]
$$

Move: $\Delta'_{step} = 0.5 \times d_{coarse} \times \hat{\mathbf{h}} = [1.00, 0.69, 0, 0, 0]$

New $\Delta'$ remaining:

$$
\Delta'_{after1} = [1.00,\; 0.69,\; 0.43,\; 1.00,\; 0.16]
$$

Un-whiten this step to real motor commands: You need to move force +1.0 N (since $\lambda_2$ maps directly) and move shoulder+elbow together by $0.69 \times \sqrt{1.98} \approx 0.97$ in that combined direction. In original coordinates, that's roughly $\Delta_{real} \approx [0.68, 0.68, 0, 1.0, 0]$. You moved *both* shoulder and elbow together, as you must.

**Step 2 — Medium, bring in wrist**
Now $d_{coarse} = \sqrt{1.0^2 + 0.69^2} = 1.22$. Still > 1.0, but let's say threshold for medium is 1.5, so we switch.

Heading in top 3:

$$
\hat{\mathbf{h}}_{medium} = [1.00, 0.69, 0.43] / 1.29 = [0.78, 0.53, 0.33]
$$

Move 30%:

$$
\Delta'_{step} = [0.30, 0.21, 0.13]
$$

Remaining:

$$
\Delta'_{after2} = [0.70,\; 0.48,\; 0.30,\; 1.00,\; 0.16]
$$

Notice temperature ( $1.00$) is now the *largest* remaining component, but we ignored it because it's in the fine lens. That's intentional — we don't care about 0.5°C when we're still 1.2 units away in posture.

**Step 3 — Fine, now temperature matters**
Now $d_{coarse} = \sqrt{0.70^2 + 0.48^2} = 0.85 < 1.0$. Switch to fine lens.

Full heading:

$$
\hat{\mathbf{h}}_{fine} = [0.70, 0.48, 0.30, 1.00, 0.16] / 1.34 = [0.52, 0.36, 0.22, 0.75, 0.12]
$$

Profile now: 56% temperature, 27% force, rest small.

**Diagnosis flips:** At coarse level, it was "fix force and posture." At fine level, it's "posture is basically right, now fix temperature."

But check resolution: The stiff direction $\mathbf{u}_5$ component is $0.16$. That's > $\epsilon' = 0.10$, so it's resolvable, barely. If it had been $0.05$, we would zero it and not try to do an impossible shoulder-without-elbow micro-adjustment.

Move 10%:

$$
\Delta'_{step} = [0.07, 0.05, 0.03, 0.10, 0.016]
$$

Remaining distance $d_{fine} \approx 1.21$. You're now in the fine-tuning regime, taking tiny steps.

### What this example proves

1.  **Naive distance misled you:** It said force was 80% of the problem. Whitened coarse lens said force was 68%, posture 32%. Fine lens said temperature was actually the biggest remaining issue.

2.  **Correlation saved you from an impossible move:** Without $\Sigma$, you might have tried to move shoulder alone to $1.0$ and elbow alone to $0.95$ as separate steps. With $\Sigma$, you moved them as one natural axis $\mathbf{u}_1$.

3.  **The lens prevented noise-chasing:** In Step 1, you ignored temperature entirely, even though it was 1.0 sigma away. That was correct — fixing temperature first would have been wasted motion while posture was still way off.

4.  **Per-dimension + collected together:** At each step you had both: a single number $d$ for "how far" and a profile vector for "why."

---
