@echo off
rem ===================================================================
rem Local stub for the queue query command (NOT Slurm). FLOW_STUB_SQUEUE_MODE
rem selects the scenario so the regression can verify all branches of
rem ui.job_is_running offline:
rem   running  -> prints job id 4242        (exact column hit -> True)
rem   invalid  -> rc 1 + "Invalid job id"   (job already left -> False, no deadlock)
rem   down     -> rc 1 + "cannot contact"   (infra failure -> conservative True)
rem   unset    -> rc 0, no output           (not in queue -> False)
rem ASCII only on purpose: cmd.exe reads this file in the OEM code page.
rem ===================================================================
set MODE=%FLOW_STUB_SQUEUE_MODE%
if "%MODE%"=="running" (
  echo 4242
  exit /b 0
)
if "%MODE%"=="invalid" (
  echo slurm_load_jobs error: Invalid job id specified 1>&2
  exit /b 1
)
if "%MODE%"=="down" (
  echo Unable to contact slurm controller 1>&2
  exit /b 1
)
exit /b 0
