# Python-to-Rust Starter Guide (`PyO3` + `maturin`)

## The 95 / 5 Production Pattern
Keep **95%** of your application (routing, orchestration, configs, LLM prompts) in **Python**, profile with `py-spy`, and move only the **5% CPU-bound hot loop** (tokenization, JSON validation, vector math, parsing) into **Rust** via `PyO3`.

---

## 1. 60-Second Project Bootstrap (`maturin`)

```bash
pip install maturin
maturin new fast_core --bindings pyo3
cd fast_core
maturin develop --release
```

---

## 2. Releasing the Python GIL for True Multi-Core Parallelism (`src/lib.rs`)

```rust
use pyo3::prelude::*;
use rayon::prelude::*;

/// Computes cosine-like dot products across batches in parallel with the GIL released.
#[pyfunction]
fn batch_score_parallel(py: Python<'_>, items: Vec<f64>, weight: f64) -> PyResult<Vec<f64>> {
    // Release CPython's Global Interpreter Lock so all CPU cores run concurrently!
    let out = py.allow_threads(move || {
        items
            .par_iter()
            .map(|x| (x * weight).tanh())
            .collect::<Vec<f64>>()
    });
    Ok(out)
}

#[pymodule]
fn fast_core(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(batch_score_parallel, m)?)?;
    Ok(())
}
```

---

## 3. Calling It Cleanly From Python (Zero FFI Boilerplate)

```python
import fast_core

scores = fast_core.batch_score_parallel([0.15, 0.82, 1.44, 2.10], 1.75)
print(scores)  # Runs compiled SIMD + Rayon threads at native Rust speed
```

## 4. Boundary Performance Checklist
1. **Cross the FFI boundary in coarse batches**, not inside a 1,000,000-iteration Python `for` loop (avoid per-call FFI conversion overhead).
2. **Pass zero-copy buffers** (`numpy` / Arrow / `PyBytes`) instead of copying giant nested `dict` objects when possible.
3. **Always call `py.allow_threads(...)`** around pure Rust compute >= `50 µs` so other Python asyncio/threads keep serving traffic.
