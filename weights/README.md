# Final policy weights

- `teacher_101-04_model_7000.pt`
  Base/teacher policy (privileged height scan), run `101-04-base-delay`.
  `model_7000` is the last segment checkpoint; together with the earlier
  segments it corresponds to 15000 total training iterations.

- `student_101-06_model_4800.pt`
  Camera + action-delay distillation student, run `101-06-distill-cont`.
  `model_4800` is the final segment checkpoint (about 5000 total student
  iterations). Contains `depth_encoder_state_dict` and `depth_actor_state_dict`.

Both are Torch checkpoints saved by rsl_rl (`model_state_dict`,
`estimator_state_dict`, `optimizer_state_dict`, ...).
