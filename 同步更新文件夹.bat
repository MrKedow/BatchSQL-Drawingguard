@echo off
setlocal enabledelayedexpansion

:: 定义需要复制的三个源文件夹
set "folders=1.客户资料 2.交流邮件 3.内部沟通"

:: 创建临时列表文件
set "listfile=%temp%\folderlist.txt"
dir /b /ad > "%listfile%"

:: 遍历当前目录下的所有文件夹
for /f "usebackq delims=" %%d in ("%listfile%") do (
    set "skip="
    :: 检查是否是需要排除的三个源文件夹
    for %%s in (%folders%) do (
        if "%%d" == "%%s" set skip=1
    )
    :: 如果不是源文件夹，则进行复制操作
    if not defined skip (
        echo 正在更新文件夹: %%d
        for %%s in (%folders%) do (
            if exist "%%s" (
                robocopy "%%s" "%%d\%%s" /E /MIR /NP /NFL /NDL > nul 2>&1
            )
        )
    )
)

:: 清理临时文件
del "%listfile%" > nul 2>&1

echo.
echo 所有目标文件夹已同步更新。
echo 请确认已存档负责人发送和TMC上传的最新邮件与客户资料。
echo.
pause