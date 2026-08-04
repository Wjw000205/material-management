param(
  [Parameter(Mandatory = $true)]
  [string]$MsiPath,

  [Parameter(Mandatory = $true)]
  [string]$ExtractPath,

  [Parameter(Mandatory = $true)]
  [string]$TargetPath
)

$ErrorActionPreference = "Stop"

function Get-MsiRows {
  param(
    [object]$Database,
    [string]$Query,
    [string[]]$Columns
  )

  $view = $Database.GetType().InvokeMember("OpenView", "InvokeMethod", $null, $Database, @($Query))
  $null = $view.GetType().InvokeMember("Execute", "InvokeMethod", $null, $view, $null)
  $rows = @()
  while ($true) {
    $record = $view.GetType().InvokeMember("Fetch", "InvokeMethod", $null, $view, $null)
    if ($null -eq $record) {
      break
    }
    $row = [ordered]@{}
    for ($i = 0; $i -lt $Columns.Count; $i++) {
      $row[$Columns[$i]] = $record.GetType().InvokeMember("StringData", "GetProperty", $null, $record, $i + 1)
    }
    $rows += [pscustomobject]$row
  }
  return ,$rows
}

function Get-LongName {
  param([string]$DefaultDir)
  if ([string]::IsNullOrWhiteSpace($DefaultDir) -or $DefaultDir -eq ".") {
    return ""
  }
  if ($DefaultDir.Contains("|")) {
    $DefaultDir = $DefaultDir.Split("|")[-1]
  }
  if ($DefaultDir.Contains(":")) {
    $DefaultDir = $DefaultDir.Split(":")[0]
  }
  if ([string]::IsNullOrWhiteSpace($DefaultDir) -or $DefaultDir -eq ".") {
    return ""
  }
  return $DefaultDir
}

$msi = Resolve-Path -LiteralPath $MsiPath
$extract = Resolve-Path -LiteralPath $ExtractPath
New-Item -ItemType Directory -Force -Path $TargetPath | Out-Null
$target = Resolve-Path -LiteralPath $TargetPath

$installer = New-Object -ComObject WindowsInstaller.Installer
$database = $installer.GetType().InvokeMember("OpenDatabase", "InvokeMethod", $null, $installer, @($msi.Path, 0))

$directoryRows = Get-MsiRows $database "SELECT ``Directory``, ``Directory_Parent``, ``DefaultDir`` FROM ``Directory``" @("Directory", "Parent", "DefaultDir")
$componentRows = Get-MsiRows $database "SELECT ``Component``, ``Directory_`` FROM ``Component``" @("Component", "Directory")
$fileRows = Get-MsiRows $database "SELECT ``File``, ``Component_``, ``FileName`` FROM ``File``" @("File", "Component", "FileName")

$directoryById = @{}
foreach ($row in $directoryRows) {
  $directoryById[$row.Directory] = $row
}

$pathCache = @{}
function Resolve-MsiDirectory {
  param([string]$DirectoryId)
  if ([string]::IsNullOrWhiteSpace($DirectoryId)) {
    return ""
  }
  if ($pathCache.ContainsKey($DirectoryId)) {
    return $pathCache[$DirectoryId]
  }
  if (-not $directoryById.ContainsKey($DirectoryId)) {
    $pathCache[$DirectoryId] = ""
    return ""
  }
  $row = $directoryById[$DirectoryId]
  $name = Get-LongName $row.DefaultDir
  $parentPath = Resolve-MsiDirectory $row.Parent
  if ([string]::IsNullOrWhiteSpace($parentPath)) {
    $resolved = $name
  } elseif ([string]::IsNullOrWhiteSpace($name)) {
    $resolved = $parentPath
  } else {
    $resolved = Join-Path $parentPath $name
  }
  if ($resolved -eq "SourceDir") {
    $resolved = ""
  }
  $pathCache[$DirectoryId] = $resolved
  return $resolved
}

$componentDirectory = @{}
foreach ($row in $componentRows) {
  $componentDirectory[$row.Component] = Resolve-MsiDirectory $row.Directory
}

$created = 0
$missing = 0
$existing = 0
foreach ($row in $fileRows) {
  $source = Join-Path $extract.Path $row.File
  if (-not (Test-Path -LiteralPath $source -PathType Leaf)) {
    $missing += 1
    continue
  }

  $fileName = Get-LongName $row.FileName
  $relativeDir = $componentDirectory[$row.Component]
  $destinationDir = if ([string]::IsNullOrWhiteSpace($relativeDir)) { $target.Path } else { Join-Path $target.Path $relativeDir }
  New-Item -ItemType Directory -Force -Path $destinationDir | Out-Null
  $destination = Join-Path $destinationDir $fileName

  if (Test-Path -LiteralPath $destination) {
    $existing += 1
    continue
  }
  New-Item -ItemType HardLink -Path $destination -Target $source | Out-Null
  $created += 1
}

$soffice = Get-ChildItem -LiteralPath $target.Path -Recurse -Filter soffice.exe -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName
[pscustomobject]@{
  target = $target.Path
  created = $created
  existing = $existing
  missing = $missing
  soffice = $soffice
} | ConvertTo-Json -Depth 3
