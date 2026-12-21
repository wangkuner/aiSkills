# Engineering and numerical research analysis

Apply fields that matter to the question and mark unavailable or inapplicable information explicitly. Add domain observations to each paper's extraction `domain_details`, using evidence IDs for important technical claims.

In a methods review, distinguish the physical model, the choice of state or approximation space, the equation enforcement and numerical solver, and any estimation, control or other task built on top. Use the common governing formulation to explain which layer differs between competing methods. A controller comparison on a shared plant model is not a benchmark of two model families; a higher-order integrator does not by itself enlarge the admissible deformation space.

## What to extract

- **Mathematical and physical formulation:** governing equations, constitutive relations, kinematics, constraints, initial/boundary conditions, units and nondimensionalization, assumptions and operating regimes. Record precise equation or page locators, variable definitions, and sign conventions where relevant.
- **Numerical representation:** spatial and temporal discretization, basis/order, mesh or particle resolution, time step, geometry and dimensionality, stabilization, quadrature, coupling, and boundary enforcement.
- **Algorithms:** solver/update scheme, linear/nonlinear iterations, tolerance and convergence criterion, preconditioner, contact or optimization strategy, training data and architectures for learned methods, complexity and memory scaling (stated or derived; label which).
- **Accuracy and robustness:** error metrics and reference solution, convergence orders, mesh/time-step independence, conservation, stability, sensitivity, failure modes and reproducibility. Distinguish theoretical guarantees from empirical observations.
- **Verification and validation:** analytical/manufactured solutions, high-fidelity baselines, experimental measurements, benchmark definition, uncertainties and ablations. Identify verification of numerical implementation separately from validation of physical model.
- **Robotics:** state/control formulation, dynamics assumptions, sensors, actuator and contact constraints, task and environment, simulation-to-real transfer, controller/planner timing, success criteria, baselines, and safety or failure evidence.

## Fair performance comparisons

Record benchmark name, problem size/DOFs, mesh or resolution, order, timestep, accuracy target, convergence thresholds, hardware (CPU/GPU model and count), precision, implementation/library, parallelism, timing boundaries (setup, solve, training, inference, preprocessing), run count, and statistical variability when available. Compare comparable workloads and error tolerances. Do not convert incompatible timings into a speedup, compare unequal accuracy as equal, or infer algorithmic asymptotic scaling from a single runtime. Attribute reported ratios to the benchmark and distinguish measured values from derived comparisons. Show missing benchmark conditions in tables. Explain whether discrepancies reflect algorithm, implementation, hardware, physical assumption, or experimental setup when the evidence supports that attribution.

Keep each headline comparison tied to the specific source row or passage: record the task or load case, model variants in reported order, metric and units, and what the measurement actually includes. Before delivery, compare the sentence or table cell against that whole record, not just the numbers. For example, timings for dynamic Jacobian assembly cannot be described as static equilibrium solve times even if both appear in the same experiment section. If other task-relevant metrics reverse the ranking, report that trade-off alongside the headline metric rather than generalizing from the most favorable outcome.

## Mathematical verification

Inspect the original equation, definition, figure or table, not just OCR or rendered text extraction. Check indices, derivatives, signs, units, dimensions, variables, assumptions and conditions. Re-derive only when needed and show intermediate steps; label a derived equation or recomputed metric as the reviewer's result and cite its premises. Cross-check numerical claims, values, units, and denominators against the original table/figure and avoid reading unjustified precision from plots.
