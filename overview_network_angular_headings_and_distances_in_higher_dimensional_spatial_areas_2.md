Let's build a heading system from scratch, the way you'd do it for a drone, a game character, or a robot arm.

We'll go 2D → 3D → n-D, because each step reveals why the previous tool breaks.

### The Problem We're Solving

At any moment, your agent has:

- **Position:** $\mathbf{p}$ — where am I?
- **Heading:** $\hat{\mathbf{h}}$ — which way am I facing? (a unit vector, $\|\hat{\mathbf{h}}\| = 1$)
- **Target:** $\mathbf{t}$ — where do I want to go?

We need to answer 3 questions, every frame:
1. How far to target?
2. What angle do I need to turn?
3. Which way do I turn?

### 1. The 2D Version (Top-down game, ground robot)

This is the complex number case. It's clean.

**Desired heading:**

$$
\mathbf{d} = \mathbf{t} - \mathbf{p}
$$

$$
\hat{\mathbf{d}} = \frac{\mathbf{d}}{\|\mathbf{d}\|}
$$

**Distance:** $\|\mathbf{d}\|$

**Angle to turn:** Use both dot and cross (in 2D, cross is a scalar):

$$
\cos\theta = \hat{\mathbf{h}} \cdot \hat{\mathbf{d}}
$$

$$
\sin\theta = \hat{h}_x \hat{d}_y - \hat{h}_y \hat{d}_x
$$

Then $\theta = \text{atan2}(\sin\theta, \cos\theta)$ gives you signed angle from - $\pi$ to $\pi$.

Positive = turn left, negative = turn right. That's your steering command.

In complex form, this is even prettier. If current heading is $e^{i\theta_h}$ and desired is $e^{i\theta_d}$:

$$
\text{turn} = \arg\left(\frac{e^{i\theta_d}}{e^{i\theta_h}}\right) = \theta_d - \theta_h
$$

Multiply to rotate, divide to find the difference. That's why 2D navigation code loves complex numbers.

### 2. The 3D Version (Drone, spacecraft, FPS camera)

Now a single angle isn't enough. You have **yaw** (left/right), **pitch** (up/down), and **roll** (tilt). And order matters.

**Don't use Euler angles** (yaw-pitch-roll) for the internal math. They suffer from gimbal lock — when pitch = 90°, yaw and roll become the same thing and you lose a degree of freedom.

Instead, store orientation as either:

**Option A: A basis (3 vectors)**

$$
\mathbf{forward} = \hat{\mathbf{h}}, \quad \mathbf{right}, \quad \mathbf{up}
$$

They must stay orthonormal: all length 1, all perpendicular to each other. This is a rotation matrix.

To turn toward a target, you don't rotate by one angle. You build the *desired* basis:

$$
\hat{\mathbf{d}} = \text{normalize}(\mathbf{t} - \mathbf{p})
$$

$$
\mathbf{right}_{desired} = \text{normalize}(\mathbf{worldUp} \times \hat{\mathbf{d}})
$$

$$
\mathbf{up}_{desired} = \hat{\mathbf{d}} \times \mathbf{right}_{desired}
$$

Then you interpolate from current basis to desired basis. That's called **slerp** if you use quaternions.

**Option B: Quaternions (what games actually do)**

Store orientation as $q$. To rotate by angle $\theta$ around axis $\hat{\mathbf{a}}$:

$$
q_{rot} = \cos(\theta/2) + \sin(\theta/2)(a_x i + a_y j + a_z k)
$$

To turn toward target:
1. Find rotation axis: $\hat{\mathbf{a}} = \text{normalize}(\hat{\mathbf{h}} \times \hat{\mathbf{d}})$
2. Find angle: $\theta = \arccos(\hat{\mathbf{h}} \cdot \hat{\mathbf{d}})$
3. Build $q_{rot}$ as above, then $q_{new} = q_{rot} * q_{old}$

For smooth turning, don't jump all the way. Use:

$$
q_{new} = \text{slerp}(q_{old}, q_{desired}, t)
$$

where $t$ is like $0.05$ per frame for a slow drone, $0.2$ for a snappy game character.

That gives you the shortest path rotation in 3D, no gimbal lock.

### 3. The n-D Version (Robot arm, ML embeddings, abstract space)

Now generalize. Say your "agent" lives in $\mathbb{R}^n$. This could be:
- A 7-joint robot arm (7-D configuration space)
- A recommendation system (512-D embedding space)
- A 4D visualization

You can't visualize it, but the math is identical to 3D, just without cross product.

**You lose the cross product.** In 3D, $\mathbf{a} \times \mathbf{b}$ gives you the rotation axis. In n-D, there is no single axis — there is a *plane* of rotation.

What you keep:
- **Distance:** $\|\mathbf{t} - \mathbf{p}\|$
- **Cosine similarity:** $\cos\theta = \hat{\mathbf{h}} \cdot \hat{\mathbf{d}}$ — this is THE heading metric in ML. When you hear "cosine similarity" for search, it's literally "how aligned are these two headings in high-D space?"

To actually *rotate* in n-D, you use a **rotation in the plane spanned by $\hat{\mathbf{h}}$ and $\hat{\mathbf{d}}$**.

Step 1: Make an orthonormal basis for that 2D plane (Gram-Schmidt):

$$
\mathbf{u} = \hat{\mathbf{h}}
$$

$$
\mathbf{v} = \text{normalize}(\hat{\mathbf{d}} - (\hat{\mathbf{d}} \cdot \mathbf{u})\mathbf{u})
$$

Now $\mathbf{u}$ and $\mathbf{v}$ are like your local $x$ and $y$ in that plane.

Step 2: Rotate inside that plane by angle $\theta$:

$$
\hat{\mathbf{h}}_{new} = \cos(\theta) \mathbf{u} + \sin(\theta) \mathbf{v}
$$

If you only rotate by a small $\Delta\theta$ per step:

$$
\hat{\mathbf{h}}_{new} = \cos(\Delta\theta) \mathbf{u} + \sin(\Delta\theta) \mathbf{v}
$$

Everything else in your state stays untouched. You're only steering in the 2D slice that matters.

This is exactly how gradient descent "turns" toward a target in high dimensions, and how a robot arm interpolates in joint space.

### Putting It Together: A Universal Steering Loop

This works in 2D, 3D, or 100D:

```
every frame:
  d = target - position
  distance = ||d||
  if distance < threshold: arrived

  desired_heading = d / distance
  cos_theta = dot(current_heading, desired_heading)
  theta = acos(clamp(cos_theta, -1, 1))

  # Turn a little bit, not all at once
  turn_amount = min(theta, max_turn_rate * dt)
  current_heading = rotate_in_plane(current_heading, desired_heading, turn_amount)

  # Move forward along heading
  position += current_heading * speed * dt
```

In 2D, `rotate_in_plane` is multiply by $e^{i\Delta\theta}$.
In 3D, it's quaternion multiplication.
In n-D, it's the $\cos / \sin$ blend above.

Same loop, different rotation engine.

---
