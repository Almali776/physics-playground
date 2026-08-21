---
title: Mathematics You Will Need
topics: []
---

### Approximations that do most of the work

- $\sin\theta \approx \theta$, $\quad \cos\theta \approx 1 - \frac{\theta^2}{2}$, $\quad \tan\theta \approx \theta$ — small angles, in radians.
- $(1 + x)^n \approx 1 + nx$ — the binomial approximation; this is where $\gamma \approx 1 + \frac{v^2}{2c^2}$ comes from.
- $e^x \approx 1 + x$, $\quad \ln(1 + x) \approx x$ — for small $x$.
- Keeping the *next* term is how you find out whether the first one was enough.

### Calculus

- $\frac{d}{dx}x^n = nx^{n-1}$, $\quad \frac{d}{dx}e^{ax} = ae^{ax}$, $\quad \frac{d}{dx}\ln x = \frac{1}{x}$
- $\frac{d}{dx}\sin x = \cos x$, $\quad \frac{d}{dx}\cos x = -\sin x$
- $\int x^n dx = \frac{x^{n+1}}{n+1}$ for $n \neq -1$, $\quad \int \frac{dx}{x} = \ln|x|$
- $\int_0^\infty e^{-ax^2} dx = \frac{1}{2}\sqrt{\frac{\pi}{a}}$ — the Gaussian integral, everywhere in statistical mechanics.
- $\int_0^\infty x e^{-ax^2} dx = \frac{1}{2a}$

### Vectors

- $\vec{a}\cdot\vec{b} = ab\cos\theta$ — scalar, largest when parallel.
- $|\vec{a}\times\vec{b}| = ab\sin\theta$ — vector, largest when perpendicular, direction by the right hand.
- $\nabla f$ — gradient: points uphill, magnitude is the slope.
- $\nabla\cdot\vec{F}$ — divergence: how much the field spreads out from a point.
- $\nabla\times\vec{F}$ — curl: how much the field circulates around a point.

### Complex exponentials

- $e^{i\theta} = \cos\theta + i\sin\theta$ — Euler's formula.
- $\cos\theta = \frac{e^{i\theta} + e^{-i\theta}}{2}$, $\quad \sin\theta = \frac{e^{i\theta} - e^{-i\theta}}{2i}$
- Writing an oscillation as $Ae^{i\omega t}$ and taking the real part at the end turns differential equations into algebra.

### Uncertainty in the laboratory

- $\delta f = \sqrt{\left(\frac{\partial f}{\partial x}\delta x\right)^2 + \left(\frac{\partial f}{\partial y}\delta y\right)^2}$ — propagation for independent errors.
- Sums: add absolute uncertainties in quadrature. Products and quotients: add *relative* uncertainties in quadrature.
- $\sigma_{\bar{x}} = \frac{\sigma}{\sqrt{N}}$ — the standard error of a mean, and the reason more data helps only slowly.
- A quantity averaged over $N$ random events fluctuates by roughly $\frac{1}{\sqrt{N}}$ — which is exactly what the pressure readout in the ideal gas demo is doing.
