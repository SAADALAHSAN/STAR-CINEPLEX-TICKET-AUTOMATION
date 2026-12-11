Set fso = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")
baseDir = fso.GetParentFolderName(WScript.ScriptFullName)
appDir = fso.BuildPath(baseDir, "app")
botPy = fso.BuildPath(appDir, "bot.py")

localAppData = shell.ExpandEnvironmentStrings("%LOCALAPPDATA%")
pyw = "pythonw"
candidates = Array( _
    localAppData & "\Programs\Python\Python313\pythonw.exe", _
    localAppData & "\Programs\Python\Python312\pythonw.exe", _
    localAppData & "\Programs\Python\Python311\pythonw.exe" _
)
For Each candidate In candidates
    If fso.FileExists(candidate) Then
        pyw = candidate
        Exit For
    End If
Next

shell.CurrentDirectory = appDir
shell.Run """" & pyw & """ """ & botPy & """ --app", 0, False
