# Final policy weights

- `teacher_101-04_total15000.pt`
  Base/teacher policy (privileged height scan).
  **Total 15000 training iterations**: 6000 (101-01-base) + 2000 without
  delay (101-03-base-cont) + 7000 with 20 ms action delay (101-04-base-delay).
  The file is the `model_7000` checkpoint of the last segment.

- `student_101-06_total5000.pt`
  Camera + action-delay distillation student.
  **Total about 5000 student iterations**: 200 (101-05-distill) + 4600
  (101-06-distill-cont, checkpoint `model_4600`) + 200 (101-07-distill-tail,
  to save a checkpoint at the final iteration).
  Contains `depth_encoder_state_dict` and `depth_actor_state_dict`.

Both are Torch checkpoints saved by rsl_rl (`model_state_dict`,
`estimator_state_dict`, `optimizer_state_dict`, ...).
