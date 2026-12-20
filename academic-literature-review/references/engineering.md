# Engineering and numerical research analysis

Apply fields that matter to the question and mark unavailable or inapplicable information explicitly. Add domain observations to each paper's extraction `domain_details`, using evidence IDs for important technical claims.

## What to extract

- **Mathematical and physical formulation:** governing equations, constitutive relations, kinematics, constraints, initial/boundary conditions, units and nondimensionalization, assumptions and operating regimes. Record precise equation or page locators, variable definitions, and sign conventions where relevant.
- **Numerical representation:** spatial and temporal discretization, basis/order, mesh or particle resolution, time step, geometry and dimensionality, stabilization, quadrature, coupling, and boundary enforcement.
- **Algorithms:** solver/update scheme, linear/nonlinear iterations, tolerance and convergence criterion, preconditioner, contact or optimization strategy, training data and architectures for learned methods, complexity and memory scaling (stated or derived; label which).
- **Accuracy and robustness:** error metrics and reference solution, convergence orders, mesh/time-step independence, conservation, stability, sensitivity, failure modes and reproducibility. Distinguish theoretical guarantees from empirical observations.
- **Verification and validation:** analytical/manufactured solutions, high-fidelity baselines, experimental measurements, benchmark definition, uncertainties and ablations. Identify verification of numerical implementation separately from validation of physical model.
- **Robotics:** state/control formulation, dynamics assumptions, sensors, actuator and contact constraints, task and environment, simulation-to-real transfer, controller/planner timing, success criteria, baselines, and safety or failure evidence.

## Fair performance comparisons

Record benchmark name, problem size/DOFs, mesh or resolution, order, timestep, accuracy target, convergence thresholds, hardware (CPU/GPU model and count), precision, implementation/library, parallelism, timing boundaries (setup, solve, training, inference, preprocessing), run count, and statistical variability when available. Compare comparable workloads and error tolerances. Do not convert incompatible timings into a speedup, compare unequal accuracy as equal, or infer algorithmic asymptotic scaling from a single runtime. Attribute reported ratios to the benchmark and distinguish measured values from derived comparisons. Show missing benchmark conditions in tables. Explain whether discrepancies reflect algorithm, implementation, hardware, physical assumption, or experimental setup when the evidence supports that attribution.

## Mathematical verification

Inspect the original equation, definition, figure or table, not just OCR or rendered text extraction. Check indices, derivatives, signs, units, dimensions, variables, assumptions and conditions. Re-derive only when needed and show intermediate steps; label a derived equation or recomputed metric as the reviewer's result and cite its premises. Cross-check numerical claims, values, units, and denominators against the original table/figure and avoid reading unjustified precision from plots.
