# Rust Ownership & Borrow Checker Visual Guide

## 1. The 3 Compile-Time Ownership Laws
1. **Single Owner:** Every heap allocation (`String`, `Vec<T>`, `Box<T>`) has **exact one owner** variable at any point.
2. **Move by Default (`=`):** Reassigning a heap type transfers ownership and **compile-time invalidates** the previous binding (`error[E0382]`), preventing double-free and use-after-free.
3. **Drop on Scope Exit (`}`):** The compiler inserts deterministic `drop()` calls right where the owner's scope ends — **0 ms Garbage Collector pauses**.

---

## 2. The Aliasing XOR Mutability Rule (`&T` vs `&mut T`)

| Access Mode | Syntax | Allowed Simultaneously | Prevents |
| :--- | :--- | :--- | :--- |
| **Shared Borrow** | `&T` | Unlimited `&T` readers, **0** `&mut T` writers | Unexpected mutation mid-read |
| **Mutable Borrow** | `&mut T` | **Exactly 1** `&mut T` writer, **0** `&T` readers | Data races & iterator invalidation |

```rust
fn main() {
    let mut buf = String::from("packet");
    let r1 = &buf;
    let r2 = &buf;
    println!("{r1}, {r2}"); // r1 & r2 last used here (Non-Lexical Lifetimes)

    let w1 = &mut buf;      // SAFE: no active readers remain
    w1.push_str("_ok");
}
```

---

## 3. When You Actually Need Smart Pointers or `unsafe`
- **`Rc<T>` / `Arc<T>`:** Explicit reference-counted shared ownership (single-thread / thread-safe atomic).
- **`Mutex<T>` / `RwLock<T>`:** Enforces the XOR mutability rule at runtime across threads.
- **`unsafe { ... }`:** Required for C FFI, raw hardware pointers, or custom allocators — isolate inside small safe wrapper modules and run **`cargo miri test`** in CI to catch undefined behavior.
