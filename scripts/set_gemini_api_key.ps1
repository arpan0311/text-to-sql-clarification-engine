$ErrorActionPreference = "Stop"

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

$form = New-Object System.Windows.Forms.Form
$form.Text = "Set Gemini API key"
$form.Size = New-Object System.Drawing.Size(520, 175)
$form.StartPosition = "CenterScreen"
$form.FormBorderStyle = [System.Windows.Forms.FormBorderStyle]::FixedDialog
$form.MaximizeBox = $false
$form.MinimizeBox = $false

$label = New-Object System.Windows.Forms.Label
$label.Text = "Paste the full Gemini API key below. The key will be masked."
$label.AutoSize = $true
$label.Location = New-Object System.Drawing.Point(16, 18)
$form.Controls.Add($label)

$keyBox = New-Object System.Windows.Forms.TextBox
$keyBox.Location = New-Object System.Drawing.Point(16, 48)
$keyBox.Size = New-Object System.Drawing.Size(470, 25)
$keyBox.UseSystemPasswordChar = $true
$keyBox.ShortcutsEnabled = $true
$form.Controls.Add($keyBox)

$saveButton = New-Object System.Windows.Forms.Button
$saveButton.Text = "Save key"
$saveButton.Location = New-Object System.Drawing.Point(300, 90)
$saveButton.Size = New-Object System.Drawing.Size(90, 28)
$saveButton.DialogResult = [System.Windows.Forms.DialogResult]::OK
$form.Controls.Add($saveButton)

$cancelButton = New-Object System.Windows.Forms.Button
$cancelButton.Text = "Cancel"
$cancelButton.Location = New-Object System.Drawing.Point(396, 90)
$cancelButton.Size = New-Object System.Drawing.Size(90, 28)
$cancelButton.DialogResult = [System.Windows.Forms.DialogResult]::Cancel
$form.Controls.Add($cancelButton)
$form.AcceptButton = $saveButton
$form.CancelButton = $cancelButton
$form.Add_Shown({ $keyBox.Focus() })

$apiKey = $null
try {
    $result = $form.ShowDialog()
    if ($result -ne [System.Windows.Forms.DialogResult]::OK) {
        Write-Host "Cancelled; no key was changed."
        return
    }

    $apiKey = $keyBox.Text.Trim()
    if ($apiKey.Length -lt 20) {
        throw "The input is too short. Copy the full key and paste it into the key box."
    }

    [Environment]::SetEnvironmentVariable("GEMINI_API_KEY", $apiKey, "User")
    $env:GEMINI_API_KEY = $apiKey
    Write-Host "Gemini API key was saved to your Windows user environment."
    Write-Host "This PowerShell session now has GEMINI_API_KEY."
}
finally {
    $keyBox.Clear()
    $apiKey = $null
    $form.Dispose()
}
