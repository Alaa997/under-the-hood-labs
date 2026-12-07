# Production Dockerfile Starter (Multi-Stage + Non-Root)

Drop-in hardened container template used in **EP-15: Docker Containers vs. Virtual Machines**.

## Why These 4 Rules Matter in Production
1. **Multi-Stage Build (`AS builder` -> `AS runtime`)**: Compilers, build tools, and `devDependencies` stay out of the final image — shrinking image size by 60–85%.
2. **Non-Root User (`USER appuser`)**: Containers share the host Linux kernel; never run your application as UID `0` (`root`).
3. **Drop Kernel Capabilities**: When running in production, drop all Linux capabilities and add back only what is needed:
   ```bash
   docker run --read-only --cap-drop=ALL --security-opt=no-new-privileges:true -p 8080:8080 myapp:prod
   ```
4. **Built-in `HEALTHCHECK`**: Lets Docker/orchestrators detect hung event loops or deadlocked workers automatically.
