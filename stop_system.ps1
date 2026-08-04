$ports = @(8000, 5173)

foreach ($port in $ports) {
  $owners = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue |
    Select-Object -ExpandProperty OwningProcess -Unique

  foreach ($processId in $owners) {
    if ($processId -and $processId -ne 0) {
      Stop-Process -Id $processId -Force -ErrorAction SilentlyContinue
      Write-Host "Stopped process $processId on port $port"
    }
  }
}
