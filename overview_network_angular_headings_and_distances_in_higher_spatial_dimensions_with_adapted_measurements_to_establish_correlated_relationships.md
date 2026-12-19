Covariance, or correlated values (coordinates) are where this stops being a static math problem and becomes a *learning* system.

Up until now, we assumed someone handed us:
- The weights $w_k$ (what to focus on)
- The covariance $\Sigma$ (how dimensions couple)

In reality, both change. The task changes, the environment changes, the sensors drift. If you freeze them, your headings go stale.

So the question becomes: **How does the agent learn, on the fly, what to pay attention to and how dimensions are coupled right now?**

### 1. Two things to learn, two timescales

They look similar but they learn differently:

**1. Covariance $\Sigma$ — Slow, structural learning**
This is physics. How the world is wired. A robot arm's linkage doesn't change in a second. A sensor's correlation doesn't flip randomly.

You learn this slowly, from lots of data, and you trust it.

**2. Focus weights $w_k$ — Fast, task learning**
This is attention. What matters *right now* for *this* goal. It can change in one frame. "Ignore temperature, focus on joint angles" → "Ignore joint angles, focus on gripper force."

You learn this fast, from the current error, and you forget it quickly.

If you mix them up, you get a system that's either too twitchy (re-learning physics every frame) or too rigid (can't switch tasks).

### 2. Learning $\Sigma$ online: Adaptive Whitening

You don't want to recompute eigendecomposition on 10,000 points every frame. You want to update it incrementally as new points arrive.

**The streaming update:**

You keep a running mean $\mu$ and covariance $\Sigma$.

When a new point $\mathbf{x}_t$ arrives:

$$
\mu_{new} = (1 - \alpha) \mu_{old} + \alpha \mathbf{x}_t
$$

$$
\Sigma_{new} = (1 - \alpha) \Sigma_{old} + \alpha (\mathbf{x}_t - \mu_{new})(\mathbf{x}_t - \mu_{new})^T
$$

$\alpha$ is your learning rate. Small $\alpha$ = 0.001 = slow, stable memory. Large $\alpha$ = 0.1 = fast adaptation, but noisy.

This is an exponential moving average. Old data decays. If the correlation structure drifts — say a joint starts sticking, or a sensor starts failing — $\Sigma$ will slowly rotate to match the new reality.

**The problem:** Updating $\Sigma$ is easy. Updating its inverse $\Sigma^{-1}$ and its whitening matrix $W = \Lambda^{-1/2} U^T$ is expensive if you do a full eigendecomposition every step.

In practice you do two tricks:

**Trick 1: Update in batches, not per frame.**
Update $\Sigma$ every frame (cheap), but recompute $W$ every 100 frames, or when the change is large: $\|\Sigma_{new} - \Sigma_{old}\| > \text{threshold}$.

**Trick 2: Use a low-rank update.**
You don't need all $n$ eigenvectors. You only need the top $k$ where $k << n$ — the directions that explain 95% of the variance. This is online PCA.

You maintain $U_k$ (n x k matrix). When a new point arrives, you do a small rotation of $U_k$ toward that point, using Oja's rule:

$$
U_k \leftarrow U_k + \eta (\mathbf{x}_t - U_k U_k^T \mathbf{x}_t) \mathbf{x}_t^T
$$

In plain language: "If this new point has energy outside my current natural axes, tilt my axes a little bit toward it."

This is how biological systems do it — they don't recompute the whole world, they just nudge their model.

### 3. Learning focus weights $w_k$: This is attention

Focus weights should not be hand-tuned. They should emerge from: **Which dimensions, if I get them wrong, cause the biggest task failure?**

Define a task loss $L$. For a robot reaching a target, $L$ = distance to target in whitened space. For a classifier, $L$ = classification error.

Then the relevance of dimension $k$ is:

$$
w_k \propto \left| \frac{\partial L}{\partial p_k} \right|
$$

If tweaking dimension $k$ changes the loss a lot, that dimension is important *right now*. Give it high weight.

If tweaking it does nothing, $w_k \approx 0$. Ignore it.

**How to compute this without calculus?** Use sensitivity from recent experience:

Keep a short history of your last $M$ moves and how much the loss improved:

$$
\text{Improvement} = L_{t-1} - L_t
$$

If a move was mostly in dimension $k$ and improvement was large, increase $w_k$. If a move was mostly in dimension $k$ and improvement was zero or negative, decrease $w_k$.

This is a simple Hebbian-like update:

$$
w_k \leftarrow w_k + \beta \cdot (\text{improvement}) \cdot |\Delta_k|
$$

$\beta$ is your attention learning rate — much faster than $\alpha$ for $\Sigma$. You want attention to snap.

This gives you emergent focusing:
- At the start of a reach, position dimensions get high weight, force dimensions get low weight.
- As you get close and make contact, force dimensions suddenly matter, their gradient spikes, $w_{force}$ shoots up, position weight drops.
- The agent *shifts focus* automatically.

### 4. Putting them together: Two-loop adaptive system

Now your heading system has two nested loops:

**Inner loop (fast, every frame): Control**
1. Whiten current point and target using current $W$
2. Compute heading $\hat{\mathbf{h}}'$ in whitened space
3. Apply current focus weights $w_k$ in whitened space
4. Take a step, measure new loss $L$

**Outer loop (slow, every N frames): Learn**
1. Update $\Sigma$ from recent trajectory (slow $\alpha$)
2. Recompute $W$ if needed
3. Update $w_k$ from loss improvement (fast $\beta$)

Notice the interaction: $W$ defines *what moves are possible*. $w_k$ defines *what moves are useful*.

If $W$ is wrong, you try to move in impossible directions.
If $w_k$ is wrong, you move in possible but useless directions.

Both need to be right.

### 5. The failure modes you have to guard against

Learning online creates three classic traps:

**A) Attention collapse**
$w_k$ goes to zero for all but one dimension. The agent becomes obsessed with one aspect and ignores the rest. Solution: Keep a floor, $w_k \geq w_{min} = 0.05$. Never fully blind yourself.

**B) Covariance forgetting**
If the agent stays still for a long time, $\Sigma$ collapses to zero because there's no variation. Then $W$ explodes. Solution: Only update $\Sigma$ when you're actually moving / exploring. Don't learn from stillness.

**C) Resolution chasing**
If $w_k$ gets high for a very noisy dimension, the agent will chase noise, thinking it's signal. Solution: Couple $w_k$ to resolution. Effective weight = $w_k / \epsilon_k$. If resolution is terrible, cap the weight no matter how "important" it looks.

### 6. What this looks like in practice: Attention as a lens

Imagine your agent in 100-D embedding space, searching for a document.

Initially, $w_k$ are all equal. Heading is vague, distance is meaningless (curse of dimensionality).

After 3-4 interactions where the user says "more like this, less like that", the system learns:
- Dimensions 7, 12, 45 have huge gradients — they predict user preference.
- Dimensions 3, 89 are noise — they change loss by 0.

$w_7, w_{12}, w_{45}$ blow up, others shrink to floor.

Suddenly, the effective dimensionality collapses from 100 to ∼3. Headings become sharp. Distances become meaningful again.

The agent didn't reduce dimensions by throwing data away. It *focused*.

And if the user switches tasks, the outer loop re-learns new weights in a few steps. The lens moves.

---
