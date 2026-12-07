# Software Installation & Usage Guide​​

## Download​​
- Mac (Silicon) Download​​: [link](https://randbatch.com:8443/source/download/pde_client_package/mac/UnitaryLab.zip) [Standby link](https://sjtueducn-my.sharepoint.com/:u:/g/personal/hjp3268_sjtu_edu_cn/EcBkLiXLScBFvGxHBJByQlMBSMMWuuSuJrwRdTBeu9naEg?e=Y9Uf1n)
- Windows Download: [link](https://randbatch.com:8443/source/download/pde_client_package/windows/pdeClientSetup_1.0.0.exe) [Standby link](https://sjtueducn-my.sharepoint.com/:u:/g/personal/hjp3268_sjtu_edu_cn/EcBBFOQhEe1Lg5hlaqiQHw0BnVmvHi6lUB1GANjJ1W-Iqw?e=FAjctR)

## Installation​​
### ​​Windows​​
- Run the downloaded .exe file
- Click "Yes" if UAC prompt appears
- Follow setup wizard (default path: C:\Program Files\[pdeClient])
- Optional: Check "Create Desktop Shortcut"
- Click "Install" and wait

### ​MacOS​​
- Extract the .zip file.
- Drag the .app file to ​​Applications​​ folder
- If blocked:
   - Go to System Settings → Privacy & Security → Allow

## Activation​​
⚠️ ​​Activation required on first launch​​
- Copy your ​​Device ID​​ from the pop-up
- Email it to: ​​hjp3268@sjtu.edu.cn​ with subject: pdeClient Activation Request
- You'll receive activation code within 24h
- Paste the code to unlock full features

## Basic Usage​​
### Interface Operations​​
- Language Switch​​:
   - Select Chinese/English/Français​​ in top-right corner
- Equation & Parameters​​:
    - For each type of equations, default parameters (boundary conditions, initial conditions, discretization schemes) load automatically, see details in [Paramter Reference](https://randbatch.com/unitarylab/PARAMETER_REFERENCE.html).
    - Central panel displays equations and [Schrödingerized](https://randbatch.com/unitarylab/Quantum_Computing_Guide.html#basic-introduction-to-schrodingerization-method) Hamiltonian
    - Supported implementations:
      - Classical
      - Lie-Trotter
      - Block-encoding (currently for heat equation only)
    - ​Parameter Controls​​:
      - config parameter: Toggle middle/senior user options (custom source terms for heat equation for now)
      - ​​Save Parameters​​: Export current configuration
      - ​​Upload Parameters​​: Load preset files
- Computation & Results​​:
  - Click ​​"Run"​​ to start calculation (logs display in console; click ​​Stop​​ to abort)
  - Post-calculation: Right panel shows full quantum state components and solution plots
  - Use top-right ​​Download​​ button to export data/images
  - Console displays generated quantum circuit
- ​​Help System​​:
  - ? button​​ next to parameters: hover for tooltips
  - Click ? buttons to open documentation

## Uninstall​​
- ​​Windows​​
    - Control Panel → Programs → Uninstall
- MacOS​​
    - Drag the app to ​​Trash​​ → Empty Trash