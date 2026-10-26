@echo off
rem ===================================================================
rem Local stub for the scheduler submit command (NOT Slurm, NOT the real thing).
rem Used only by samples/run_samples.py to exercise the real submit path offline:
rem ui.TaskSubmitter.submit_job calls it with cwd=work_dir; it answers with a
rem well-formed job id and records its cwd into %FLOW_STUB_RECORD% so the
rem regression can assert the cwd contract.
rem ASCII only on purpose: cmd.exe reads this file in the OEM code page.
rem ===================================================================
echo Submitted batch job 4242
if defined FLOW_STUB_RECORD cd >>"%FLOW_STUB_RECORD%"
exit /b 0
