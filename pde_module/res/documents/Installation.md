# Software Installation & Usage Guide​​

## Download​​
- Mac (Silicon) Download​​: [Default](https://sciai.randbatch.com:8443/source/download/pde_client_package/mac/UnitaryLab.zip) [OneDrive](https://sjtueducn-my.sharepoint.com/:u:/g/personal/hjp3268_sjtu_edu_cn/EcBkLiXLScBFvGxHBJByQlMBSMMWuuSuJrwRdTBeu9naEg?e=Y9Uf1n)
- Windows Download: [Default](https://sciai.randbatch.com:8443/source/download/pde_client_package/windows/pdeClientSetup_1.0.0.exe) [OneDrive](https://sjtueducn-my.sharepoint.com/:u:/g/personal/hjp3268_sjtu_edu_cn/EcBBFOQhEe1Lg5hlaqiQHw0BnVmvHi6lUB1GANjJ1W-Iqw?e=FAjctR)
- Linux-x86 (glibc2.28+) Download: [Default](https://sciai.randbatch.com:8443/source/download/pde_client_package/linux/UnitaryLab.sh) [OneDrive](https://sjtueducn-my.sharepoint.com/:u:/g/personal/hjp3268_sjtu_edu_cn/EYyqIY7WuIJItBCRKme0zz8BjewtGwisurRBpWUGUJ_iPQ?e=HcWoZX)

## Installation​​
### ​​Windows​​
1. Run the downloaded .exe file
2. Click "Yes" if UAC prompt appears
3. Follow setup wizard (default path: C:\Program Files\[pdeClient])
4. Optional: Check "Create Desktop Shortcut"
5. Click "Install" and wait

### ​MacOS​​
1. Extract the .zip file.
2. Drag the .app file to ​​Applications​​ folder
3. If blocked:
   - Go to System Settings → Privacy & Security → Allow

### Linux
⚠️ ​​The installation needs `sudo` to install the package `xclip`  

**Option 1 :** Right click the `.sh` file and choose "Run as a program"  

**Option 2 (Terminal):**  
1. Open Terminal and navigate to the download directory (e.g. `cd ~/Downloads`)  
2. Run the .sh file (e.g. `./UnitaryLab.sh`). Don't use `sudo`.


## Activation​​
⚠️ ​​Activation required on first launch​​
1. Copy your ​​Device ID​​ from the pop-up
2. Email it to: `​​hjp3268@sjtu.edu.cn`​ with subject: pdeClient Activation Request
1. You'll receive activation code within 24h
2. Paste the code to unlock full features

![](images/activate.jpg){:height="100%" width="100%"}


⚠️ If the software doesn't run successfully, please try:
```
$ vi ~/.bash_profile
```
Add the following line:
```
export QT_QPA_PLATFORM=xcb
```
and run:
```
$ source ~/.bash_profile
```
Then restart the computer. 
If there are other problems, please contact `​​hjp3268@sjtu.edu.cn`.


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
      ![](images/parameter.png){:height="100%" width="100%"}

- Computation & Results​​:
  - Click ​​"Run"​​ to start calculation (logs display in console; click ​​Stop​​ to abort)
  - Post-calculation: Right panel shows full quantum state components and solution plots
  - Use top-right ​​Download​​ button to export data/images
  - Console displays generated quantum circuit
  ![](images/run.png){:height="100%" width="100%"}
  ![](images/circuit.png){:height="100%" width="100%"}
- ​​Help System​​:
  - ? button​​ next to parameters: hover for tooltips
  - Click ? buttons to open documentation

## Uninstall​​
- ​​Windows​​
    - Control Panel → Programs → Uninstall
- MacOS​​
    - Drag the app to ​​Trash​​ → Empty Trash
- Linux
    - Run in Terminal: `./UnitaryLab.sh --uninstall`