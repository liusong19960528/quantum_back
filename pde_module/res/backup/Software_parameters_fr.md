# Document d'aide pour résoudre les équations différentielles
Ce document décrit les paramètres, les conditions limites, les conditions initiales et les schémas de discrétisation pour les différents types d'équations différentielles que nous résolons. Le document explique schrödingerization à la fin. Pour une introduction détaillée à la Schrödingerization, veuillez vous référer à  [schrödingerization](https://randbatch.com/unitarylab/guide.html#id46)。


##  Équation de la chaleur
- **Expressions mathématiques**：$\frac{\partial u}{\partial t} = a \frac{\partial^2 u}{\partial x^2} + f(x)$
- **Description**: Ceci décrit le processus de conduction du transfert de chaleur de régions à haute température à des régions à basse température dans un milieu, reflétant le mécanisme de diffusion régi par le mouvement thermique des molécules. Plus le coefficient de diffusion $a$ est élevé, plus la conduction thermique est rapide. Ce modèle s'applique à des scénarios tels que les calculs du champ de température dans le traitement thermique des métaux, la conception d'isolation des bâtiments pour les murs et l'analyse des pertes thermiques dans les puces semi-conducteurs. Il peut prédire les changements dans la distribution de température à l'intérieur des objets pendant les processus de chauffage ou de refroidissement.
- **Hamiltonien Schrödingerisé**：$H = - a \hat{\eta} \otimes \hat{p}^2 \approx a D_{\eta} \otimes D^{\Delta}$($H_2=0$ après la Schrödingerization, $U_2=0$ Simulation de Hamilton)
###  Paramètres Description：
- **a**：Coefficient de diffusion, détermine la vitesse de diffusion de chaleur. Nécessite un > 0, valeur par défaut: 0.1
- **L**：Longueur du domaine de calcul, domaine par défaut : [0,L], valeur par défaut: 17
- **T**：Temps de calcul final, intervalle de temps par défaut: [0,T], valeur par défaut: 1
###  Condition aux limites
####  Frontière de Dirichlet constante
- **Expressions mathématiques**：$u(0, t) = g_1, u(L, t) = g_2$
- **Description**: Fixer directement des quantités physiques limites en tant que valeurs constantes (telles que la température et le déplacement), comme maintenir une température constante de 0 ° C aux deux extrémités d'une tige métallique ou un déplacement fixe de 0 à l'extrémité fixe d'un support de pont, est utilisé pour simuler des systèmes physiques avec des valeurs limites claires.
- **Paramètres Description**：
    - **g1**：Valeur constante de la limite gauche, valeur par défaut 0
    - **g2**：Valeur constante de la limite droite, valeur par défaut 0

####  Frontière périodique
- **Expressions mathématiques**：$u(0, t) = u(L, t)$
- **Description**：Les grandeurs physiques des deux côtés de la limite satisfont à une continuité périodique (telle que u (0, t) = u (L, t)), similaire à la fermeture de l'espace en boucle. Il est couramment utilisé dans les modèles de circulation atmosphérique (simulation des limites fermées du climat mondial) ou les calculs de la fonction d'onde d'électrons cristallins pour éliminer les interférences frontalières provoquées par l'homme.     
- **Fonction de terme source**: par défaut $f (x) =b \sin (x) $, où b est l'amplitude, valeur par défaut 1
###  Condition initiale
####  Fonction sinus
- **Expressions mathématiques**：$u(x, 0) = b \sin(2\pi(x + c) / L)$
- **Description**：Définir la distribution initiale de la quantité physique avec une fonction sinusoidale, adaptée pour simuler les perturbations initiales périodiques, telles que la forme d'onde initiale de la vibration de la corde ou la distribution périodique de la température dans la conduction thermique.    
- **Paramètres Description**：
    - **b**：Amplitude de la fonction sin, valeur par défaut 1
    - **c**：Phase de fonction sin, valeur par défaut 0

####  Fonction discontinue 
- **Expressions mathématiques**：$u(x, 0) = b, \ x\in [0, L/2), \quad u(x, 0) = c, \ x\in [L/2, L]$
- **Description**：Utilisation de constantes fragmentaires pour caractériser les quantités physiques initiales discontinues, couramment utilisées pour simuler les états initiaux avec des interfaces brusques telles que les ondes de choc et les ondes de choc, ou des changements soudains des quantités physiques aux interfaces matérielles
- **Paramètres Description**：
    - **b**：Valeur du côté gauche de la fonction de constantes par morceau, valeur par défaut 0
    - **c**：Valeur du côté droit de la fonction de constantes par morceau, valeur par défaut 0

###  Format discret
Schéma de différence centrales
- **Expressions mathématiques**：$\Delta u_{i} \approx \frac{\Delta t}{\Delta x^2} (u_{i+1}^{n} - 2u_{i}^{n} + u_{i-1}^{n})$
- **Description**：En utilisant l'approximation des différences de deuxième ordre des dérivés spatiaux des valeurs de nœuds adjacents, adapté à la discrétisation uniforme de maillage des champs physiques lisses, tels que le calcul du gradient de température dans les problèmes de conduction thermique. 
- **Paramètres Description**：
    - **nx**：Le nombre de qubits spatiaux détermine la précision de la discrétisation spatiale, avec une valeur par défaut de 4





##  Équation de la chaleur en 2D
- **Expressions mathématiques**：$\frac{\partial u}{\partial t} = a_1 \frac{\partial^2 u}{\partial x^2} + a_2 \frac{\partial^2 u}{\partial y^2}$
- **Description**:Extend heat conduction to a two-dimensional plane while considering the temperature gradient effects in the x and y directions, suitable for planar structures such as thin plates and integrated circuit boards. For example, analyzing the temperature field distribution of multiple heat sources on a circuit board to optimize heat dissipation design, or simulating the two-dimensional heat flow distribution of the earth's crust to study geothermal resources.  
- **Hamiltonien Schrödingerisé**：$H = -\hat{\eta} \otimes \left( a_1 \hat{p}_x^2 + a_2 \hat{p}_y^2 \right) \approx D_{\eta} \otimes \left(a_1 (D^{\pm})^2 \otimes I + a_2 I \otimes (D^{\pm})^2 \right)$ ($H_2=0$ after Schrödingerization, $U_2=0$ in Hamilton simulation)

###  Paramètres Description：
- **a**：Diffusion coefficient, default values of both x and y directions : 0.1
- **L**：Length of the computational domain, default domain: [0,L] , default value: 17
- **T**：Final computational time, default time interval: [0,T] , default value: 1

###  Condition aux limites
####  Frontière de Dirichlet constante
- **Expressions mathématiques**：$u(0, t) = g_1, u(L, t) = g_2$
- **Description**: Fixer directement des quantités physiques limites en tant que valeurs constantes (telles que la température et le déplacement), comme maintenir une température constante de 0 ° C aux deux extrémités d'une tige métallique ou un déplacement fixe de 0 à l'extrémité fixe d'un support de pont, est utilisé pour simuler des systèmes physiques avec des valeurs limites claires.
- **Paramètres Description**：
    - **g1**：Valeur constante de la limite gauche, valeur par défaut 0
    - **g2**：Valeur constante de la limite droite, valeur par défaut 0

####  Frontière périodique
- **Expressions mathématiques**：$u(0, t) = u(L, t)$
- **Description**：Les grandeurs physiques des deux côtés de la limite satisfont à une continuité périodique (telle que u (0, t) = u (L, t)), similaire à la fermeture de l'espace en boucle. Il est couramment utilisé dans les modèles de circulation atmosphérique (simulation des limites fermées du climat mondial) ou les calculs de la fonction d'onde d'électrons cristallins pour éliminer les interférences frontalières provoquées par l'homme.  

###  Condition initiale
#### 2D Fonction sinus
- **Expressions mathématiques**：$u(x, y, 0) = \sin(\pi x / L) \sin(\pi y / L)$
- **Description**：Définir la distribution initiale de la quantité physique avec une fonction sinusoidale, adaptée pour simuler les perturbations initiales périodiques, telles que la forme d'onde initiale de la vibration de la corde ou la distribution périodique de la température dans la conduction thermique.     

###  Format discret
Schéma de différence centrales
- **Expressions mathématiques**：$\Delta u_{i} \approx \frac{\Delta t}{\Delta x^2} (u_{i+1}^{n} - 2u_{i}^{n} + u_{i-1}^{n})$
- **Description**：Using second-order difference approximation of spatial derivatives of adjacent node values, suitable for uniform mesh discretization of smooth physical fields, such as temperature gradient calculation in heat conduction problems.
- **Paramètres Description**：
    - **nx**：Le nombre de qubits spatiaux détermine la précision de la discrétisation spatiale, avec une valeur par défaut de 4




##  Équation d'advection
- **Expressions mathématiques**：$\frac{\partial u}{\partial t} = a \frac{\partial u}{\partial x}$
- **Description**: Décrire le processus de transport des substances (tels que les polluants et la vapeur d'eau) avec le mouvement du fluide, où la vitesse $a$ détermine la direction et le rythme de la migration des quantités physiques. En sciences de l'environnement, il peut simuler la voie de diffusion des polluants fluviaux avec le flux d'eau. En météorologie, il est utilisé pour analyser le transport de la vapeur d'eau dans la troposphère atmosphérique. En ingénierie pétrolière, il décrit le flux du pétrole brut dans les réservoirs de pétrole. 
- **Hamiltonien Schrödingerisé**：$H = -a \hat{p} \approx a \frac{D^{\pm}}{i}$(C'est la différence centrale, qui peut effectuer la simulation hamiltonienne directement. Lors de l'utilisation du format contre-vent, la Schrödingerization est nécessaire).

###  Paramètres Description  
- **a**: vitesse advective, détermine la vitesse de propagation des ondes, le format contre-vent est corrélé positivement ou négativement avec $a$, la valeur par défaut est 0.1
- **L**: Longueur du domaine de calcul, domaine par défaut: [0,L], valeur par défaut: 16

- **T**: Temps de calcul final, intervalle de temps par défaut: [0,T], valeur par défaut: 1

###  Condition aux limites
####  Frontière de Dirichlet constante
- **Description**: Fixer directement des quantités physiques limites en tant que valeurs constantes (telles que la température et le déplacement), comme maintenir une température constante de 0 ° C aux deux extrémités d'une tige métallique ou un déplacement fixe de 0 à l'extrémité fixe d'un support de pont, est utilisé pour simuler des systèmes physiques avec des valeurs limites claires.
- **Paramètres Description**：
    - **g1**：Valeur constante de la limite gauche, valeur par défaut 0
    - **g2**：Valeur constante de la limite droite, valeur par défaut 0

####  Frontière périodique
- **Expressions mathématiques**：$u(0, t) = u(L, t)$
- **Description**：Les grandeurs physiques des deux côtés de la limite satisfont à une continuité périodique (telle que u (0, t) = u (L, t)), similaire à la fermeture de l'espace en boucle. Il est couramment utilisé dans les modèles de circulation atmosphérique (simulation des limites fermées du climat mondial) ou les calculs de la fonction d'onde d'électrons cristallins pour éliminer les interférences frontalières provoquées par l'homme.  

###  Condition initiale
####  Fonction sinus
- **Expressions mathématiques**：$u(x, 0) = b \sin(2\pi(x + c) / L)$
- **Description**：Définir la distribution initiale de la quantité physique avec une fonction sinusoidale, adaptée pour simuler les perturbations initiales périodiques, telles que la forme d'onde initiale de la vibration de la corde ou la distribution périodique de la température dans la conduction thermique.   
- **Paramètres Description**：
    - **b**：Sin function amplitude, default value 1
    - **c**：Sin function phase, default value 0

####  Fonction discontinue
- **Expressions mathématiques**：$u(x, 0) = b, \ x\in [0, L/2), \quad u(x, 0) = c, \ x\in [L/2, L]$
- **Description**：Utilisation de constantes fragmentaires pour caractériser les quantités physiques initiales discontinues, couramment utilisées pour simuler les états initiaux avec des interfaces brusques telles que les ondes de choc et les ondes de choc, ou des changements soudains des quantités physiques aux interfaces matérielles
- **Paramètres Description**：
    - **b**：Valeur du côté gauche de la fonction de constantes par morceau, valeur par défaut 0
    - **c**：Valeur du côté droit de la fonction de constantes par morceau, valeur par défaut 1

###  Format discret
####  Schéma de différence centrales
- **Expressions mathématiques**：$\Delta u_{i} \approx a\frac{\Delta t}{2 \Delta x} (u_{i+1}^{n} - u_{i-1}^{n})$
- **Description**：En utilisant l'approximation de différence de premier ordre des dérivés spatiaux des valeurs de nœuds adjacents, adapté à la discrétisation uniforme de maillage de champs physiques lisses, tels que le calcul du gradient de température dans les problèmes de conduction thermique.  
- **Paramètres Description**：
    - **nx**：Le nombre de qubits spatiaux détermine la précision de la discrétisation spatiale, avec une valeur par défaut de 4


####  Upwind Scheme
- **Expressions mathématiques**：$\Delta u_{i} \approx a\frac{\Delta t}{\Delta x} (u_{i}^{n} - u_{i-1}^{n}), a > 0$
- **Description**: La sélection de la valeur du nœud amont en fonction de la direction de la vitesse advective pour approximation de la dérivée peut éviter les oscillations numériques dans les problèmes advectives. Il est couramment utilisé dans les simulations de transport directionnel tels que la diffusion des polluants fluviaux et l'advection atmosphérique.   
- **Paramètres Description**：
    - **nx**：Le nombre de qubits spatiaux détermine la précision de la discrétisation spatiale, avec une valeur par défaut de 4






##  Équation de Black-Scholes
- **Expressions mathématiques**：$\frac{\partial u}{\partial t} = a\left( r - \frac{\sigma^2}{2} \right) \frac{\partial u}{\partial x} + \frac{\sigma^2}{2} \frac{\partial^2 u}{\partial x^2} - ru$
- **Description**: Un modèle de base dans le domaine financier qui combine le taux sans risque $r$ et la volatilité de l'actif sous-jacent $\sigma$ pour décrire les changements des prix des options au fil du temps. Utilisé couramment pour la détermination des prix des options européennes, la couverture des risques de portefeuille (comme l'évaluation des options d'actions) et la capture d'opportunités d'arbitrage entre les prix du marché et les prix théoriques dans le commerce quantitatif.  
- **Prétraitement des équations**: En utilisant une forme homogène pour le prétraitement, puisque la Condition aux limites est $u_N(t)=-K e^{-rt}$, on peut introduire une nouvelle variable $mathbf{v}$ qui satisfait :
 $$ mathbf {v}_t  = -r mathbf{v}, quad mathbf {v}_0  = left[0;cdots;0; -K left( frac{r - frac{sigma^2}{2}}{2h} + frac{sigma^2}{2h^2} right)right] $$
Ensuite, l'équation originale est transformée en
    $$ \frac{d\mathbf{u}}{dt} = \mathbf{A} \mathbf{u} + \mathbf{e}_N \mathbf{e}_N^T \mathbf{v}, \quad \mathbf{A} = a\left( r - \frac{\sigma^2}{2} \right) D^\pm + \frac{\sigma^2}{2} D^\Delta - rI $$
    $$ d \begin{bmatrix}
        \mathbf{u} \\ \mathbf{v}
    \end{bmatrix} / dt= \begin{bmatrix}
        \mathbf{A} & \mathbf{e}_N \mathbf{e}_N^T \\
        \mathbf{0} & -r \mathbf{I}
    \end{bmatrix} \begin{bmatrix}
        \mathbf{u} \\ \mathbf{v}
    \end{bmatrix}  \triangleq (\tilde{H}_1 + i\tilde{H}_2) \tilde{\mathbf{u}}$$
    Ordre
    $$ H_1 = \frac{\mathbf{A} + \mathbf{A}^\dagger}{2}, \quad H_2 = \frac{\mathbf{A} - \mathbf{A}^\dagger}{2i} $$
    puis
    $$ \tilde{H}_1 = \ket{0}\bra{0} \otimes H_1 + X \otimes \ket{1}\bra{1}^{n} - \ket{1}\bra{1}\otimes rI, \quad \tilde{H}_{2} = \ket{0}\bra{0} \otimes H_2 + Y \otimes \ket{1}\bra{1}^{n} $$
- **Hamiltonien Schrödingerisé**：
  $$H = \hat{\eta} \otimes (|0\rangle \langle 0| \otimes H_1 - |1\rangle \langle 1| \otimes rI + X \otimes |1\rangle \langle 1|^n) + I \otimes (|0\rangle \langle 0| \otimes H_2 + Y \otimes |1\rangle \langle 1|^n) $$

###  Paramètres Description：
- **K**: Prix d'exercice, détermine le prix de l'action au moment de l'exercice, la valeur par défaut est de 30

- **r**: taux d'intérêt sans risque, rendement annualisé sur les actifs sans risque, valeur de défaut de 0.02
- **Sigma**: volatilité, écart type des variations des cours des actions, valeur par défaut de 0.3
- **L1**: Calculer l'extrémité la plus gauche de la région, valeur par défaut np.log(1e-4)
- **L2**: Calculer l'extrémité la plus droite de la zone de calcul, valeur par défaut np.log (10 * K)
- **T**: Calculer le temps final, temps de calcul par défaut [0, T], valeur par défaut 1

###  Condition aux limites：
Frontière de l'option européenne BS
- **Expressions mathématiques**：$u(x, t) = -e^{x}, \ x \to -\infty, \quad u(x, t) = -Ke^{-rt}, \ x \to +\infty$
- **Description**：La limite de la valeur des options pour les prix extrêmes des actifs dans les modèles financiers ($xrightarrow -infty$ pour $u=-e^x$, $xrightarrow +infty$ pour $u=-Ke^{-rt}$), utilisée dans le prix des options européennes pour gérer les conditions limites lorsque les prix des actions approchent de zéro ou de l'infini, assurant la rationalité des prix.

###  Condition initiale
Valeur initiale de l'option européenne BS
- **Expressions mathématiques**：$u(x, 0) = \max(-K, -e^{x})$
- **Description** : Valeur initiale de l'option européennes

###  Format discret
#### Schéma de différence centrales
- **Expressions mathématiques**：$\Delta u_{i} \approx  \left( r - \frac{\sigma^2}{2} \right) \frac{\Delta t}{2 \Delta x}(u_{i+1}^n-u_{i-1}^n) + \frac{\sigma^2}{2} \frac{\Delta t}{(\Delta x)^2}(u_{i+1}^n+u_{i-1}^n-2u_i^n) - ru_i^n$
- **Description**：Utilisez les approximations de différence de premier ordre et de deuxième ordre des valeurs de nœuds adjacents pour approximation des dérivées du premier et du deuxième ordre de l'espace, adaptées à la discrétisation uniforme de maillage des champs physiques lisses.   
- **Paramètres Description**：
-* * nx * *: Le nombre de qubits spatiaux détermine la précision de la discrétisation spatiale, avec une valeur par défaut de 4


##  Équation de l'onde élastique en 1D
- **Expressions mathématiques**：$\rho \frac{\partial^2 \mathbf{u}}{\partial t^2} = (\lambda + \mu) \nabla (\nabla \cdot \mathbf{u}) + \mu \nabla^2 \mathbf{u}$
- **Description**: En décrivant la propagation des ondes mécaniques (telles que les ondes sismiques et les ondes à ultrasons) dans des milieux élastiques, les coefficients de Lame $\lambda $, $\mu $ et la densité moyenne $\rho$ déterminent conjointement la vitesse de l'onde. En sismologie, il est utilisé pour inverser la structure interne de la Terre. Dans les essais non destructifs, les ondes à ultrasons sont utilisées pour détecter les fissures dans les composants métalliques. Dans l'exploration pétrolière, les données sur les ondes sismiques sont utilisées pour localiser les réservoirs souterrains de pétrole et de gaz.
- **Prétraitement des équations**：
    Formula de contrainte de vitesse: Définir les opérateurs de vitesse et de contrainte, qui peuvent transformer l'équation d'origine en une équation de premier ordre. 
    For one-dimensional cases, the elastic wave equation can be simplified as:
    $$ \rho \partial_{tt} u = (\lambda + 2\mu) \partial_{xx} u. $$
    Définissez ici la vitesse $v = \partial_t u$ et le stress $\sigma = (\lambda + 2\mu) \partial_x u$,  puis :
    $$ \rho \partial_{t} v = \partial_{x} \sigma, \quad \partial_{t} \sigma = (\lambda + 2\mu) \partial_{x} v. $$
    désigner la vitesse d'onde du milieu longitudinale comme $c_p = \sqrt{\frac{\lambda+2\mu}{\rho}}$，et ordre $\tilde{\sigma} = \sigma / \sqrt{(\lambda + 2\mu) \rho}$，puis
    $$ \partial_t v = c_p \partial_x \tilde{\sigma}, \quad \partial_t \tilde{\sigma} = c_p \partial_x v. $$
    À ce stade, l'équation est transformée en un système d'équations de premier ordre, et la simulation hamiltonienne peut être effectuée sans nécessité de Schrödingerization.

- **Hamiltonien Schrödingerisé**：$H = -|0\rangle \langle 1| \otimes \hat{p} - |1\rangle \langle 0| \otimes \hat{p} \approx \ket{0}\bra{1} \otimes \frac{D^\pm}{i} + \ket{1}\bra{0} \otimes \frac{D^\pm}{i}$
###  Paramètres Description：
- **$\rho$**：densité moyenne, affectant la vitesse de propagation des ondes, valeur par défaut 1
- **$\lambda$**：coefficient de Lame, valeur par défaut 0.4
- **$\mu$**：Second coefficient de Lame, valeur par défaut 0.15
- **L**：Calculer la longueur de la zone de calcul, zone de calcul par défaut [0, L], valeur par défaut 10
- **T**：Calculer le temps final, le temps de calcul par défaut [0, T], la valeur par défaut 1

###  Condition aux limites
Frontière périodique
- **Expressions mathématiques**：$u(0, t) = u(L, t)$
- **Description**：Les grandeurs physiques des deux côtés de la limite satisfont à une continuité périodique (telle que u (0, t) = u (L, t)), similaire à la fermeture de l'espace en boucle. Il est couramment utilisé dans les modèles de circulation atmosphérique (simulation des limites fermées du climat mondial) ou les calculs de la fonction d'onde d'électrons cristallins pour éliminer les interférences frontalières provoquées par l'homme.

###  Condition initiale
Valeur initiale de l'équation de l'onde élastique
- **Expressions mathématiques**：$v(x, 0) = 0, \quad \sigma(x,0) = \exp(-(x-5)^5)$
- **Description**: Mettre la vitesse initiale du milieu élastique à 0 et la contrainte à la distribution gaussienne, simuler l'état initial des ondes élastiques excitées par la contrainte locale, comme l'état initial des sources d'ondes sismiques ou l'impact matériel.

###  Format discret
#### Schéma de différence centrales
- **Expressions mathématiques**：$\Delta u_{i} \approx  \frac{\Delta t}{(\Delta x)^2}(u_{i+1}^n+u_{i-1}^n-2u_i^n) $
- **Description**: Utilisation de la différence entre les valeurs de nœuds adjacents pour approximation de la dérivée spatiale, adaptée à la discrétisation uniforme de maillage des champs physiques lisses. 
- **Paramètres Description**：
    - **nx**：Le nombre de qubits spatiaux détermine la précision de la discrétisation spatiale, avec une valeur par défaut de 4



##  Équation des burgers en 1D 
- **Expressions mathématiques**：$\frac{\partial \mathbf{u}}{\partial t} + u\frac{\partial \mathbf{u}}{\partial x} = \nu \frac{\partial^2u}{\partial x^2}$
- **Description**：Décrivant le comportement des ondes sous l'action combinée de convection non linéaire et de diffusion visqueuse, il est le modèle fondamental pour simuler la formation d'ondes de choc en mécanique des fluides. Le paramètre $\nu$ représente le coefficient de viscosité du mouvement, qui contrôle l'intensité des effets de diffusion. Lorsque $\nu=0$, l'équation dégénère en une équation de Burgers inviscide, et des ondes de choc discontinues peuvent apparaître dans la solution; Lorsque $\nu>0$, l'effet visqueux provoque la transition de l'onde de choc en une solution d'onde mobile lisse.
- **Prétraitement des équations**：
Méthode d'ensemble de niveaux: Prenez différents niveaux de $l$ dans la plage attendue et transformez l'équation non linéaire en une équation linéaire de Louville dimensionnelle supérieure.  
Définir la fonction d'ensemble de niveaux $\phi(t,x,p=u(t,x))=0$. Pour chaque niveau $l$, nous pouvons résoudre la fonction d'advection $\partial_t \phi + l \nabla_x \phi=0$, avec la condition initiale $\phi(0,x,l)=\delta (l-u(0,x))$. La solution de l'équation d'origine $u(t,x)$ peut être récupérée par $\frac{\int l \phi(t,x,l) dl}{\int \phi(t,x,l) dl}$.

- **Hamiltonien Schrödingerisé**：$H = l\hat{p}-\nu\hat{p}^2$ (C'est la différence centrale, qui peut effectuer la simulation hamiltonienne directement. Lors de l'utilisation du format contre-vent, la Schrödingerization est nécessaire)

###  Paramètres Description
- **$\nu$**：Coefficient de diffusion, diffusion visqueuse provoque la transition de l'onde de choc en une solution d'onde mobile lisse, avec une valeur par défaut de 0
 - **L**: Longueur du domaine de calcul, domaine par défaut: [0,L], valeur par défaut: 6
 - **T**: Temps de calcul final, intervalle de temps par défaut: [0,T], valeur par défaut: 0.6

###  Condition aux limites
####  Frontière de Dirichlet constante
- **Expressions mathématiques**：$u(0, t) = g_1, u(L, t) = g_2$
- **Description**: Fixer directement des quantités physiques limites en tant que valeurs constantes (telles que la température et le déplacement), comme maintenir une température constante de 0 ° C aux deux extrémités d'une tige métallique ou un déplacement fixe de 0 à l'extrémité fixe d'un support de pont, est utilisé pour simuler des systèmes physiques avec des valeurs limites claires.
- **Paramètres Description**：
    - **g1**：Valeur constante de la limite gauche, valeur par défaut 0
    - **g2**：Valeur constante de la limite droite, valeur par défaut 0

####  Frontière périodique
- **Expressions mathématiques**：$u(0, t) = u(L, t)$
- **Description**：Les grandeurs physiques des deux côtés de la limite satisfont à une continuité périodique (telle que u (0, t) = u (L, t)), similaire à la fermeture de l'espace en boucle. Il est couramment utilisé dans les modèles de circulation atmosphérique (simulation des limites fermées du climat mondial) ou les calculs de la fonction d'onde d'électrons cristallins pour éliminer les interférences frontalières provoquées par l'homme.  

###  Condition initiale
####  Fonction sinus
- **Expressions mathématiques**：$u(x, 0) = b \sin(2\pi(x + c) / L)$
- **Description**：Définir la distribution initiale de la quantité physique avec une fonction sinusoidale, adaptée pour simuler les perturbations initiales périodiques, telles que la forme d'onde initiale de la vibration de la corde ou la distribution périodique de la température dans la conduction thermique.   
- **Paramètres Description**：
    - **b**：Amplitude de la fonction sin, valeur par défaut 1
    - **c**：Phase de fonction Sin, valeur par défaut 0

####  Fonction discontinue
- **Expressions mathématiques**：$u(x, 0) = b, \ x\in [0, L/2), \quad u(x, 0) = c, \ x\in [L/2, L]$
- **Description**：Utilisation de constantes fragmentaires pour caractériser les quantités physiques initiales discontinues, couramment utilisées pour simuler les états initiaux avec des interfaces brusques telles que les ondes de choc et les ondes de choc, ou des changements soudains des quantités physiques aux interfaces matérielles
- **Paramètres Description**：
    - **b**：Valeur du côté gauche de la fonction de constantes par morceau, valeur par défaut 0
    - **c**：Valeur du côté droit de la fonction de constantes par morceau, valeur par défaut 1

####  Gaussian initial condition
- **Expressions mathématiques**：$u(x,0)=e^{-(x-L/2)^2}$
- **Description**：Il peut présenter efficacement des effets non linéaires (le gradient au pic gaussien est grand, ce qui fait que le front de la forme d'onde devienne plus raide et forme potentiellement des formations de choc locales) et des effets visqueux (le terme de diffusion supprime la formation de singularités d'onde de choc, ce qui entraîne une transition en douceur de la forme d'onde en ondes de voyage dissipatives).


###  Format discret
####  Schéma de différence centrales
- **Expressions mathématiques**：$\Delta u_{i} \approx - l\frac{\Delta t}{2 \Delta x} (u_{i+1}^{n} - u_{i-1}^{n})+\frac{\Delta t}{\Delta x^2}(u_{i+1}^{n} + u_{i-1}^{n}- 2 u_i^n)$ 
- **Description**：En utilisant l'approximation des différences de premier ordre et de deuxième ordre des dérivés spatiaux des valeurs de nœuds adjacents, adapté à la discrétisation uniforme de maillage des champs physiques lisses, tels que le calcul du gradient de température dans les problèmes de conduction thermique.
- **Paramètres Description**：
    - **nx**：Le nombre de qubits spatiaux détermine la précision de la discrétisation spatiale, avec une valeur par défaut de 4

####  Upwind Scheme
- **Expressions mathématiques**：$\Delta u_{i} \approx -l\frac{\Delta t}{\Delta x} (u_{i}^{n} - u_{i-1}^{n}) + \frac{\Delta t}{\Delta x^2}(u_{i+1}^{n} + u_{i-1}^{n}- 2 u_i^n), l < 0$
- **Description**: La sélection de la valeur du nœud amont en fonction de la direction de la vitesse advective pour approximation de la dérivée peut éviter les oscillations numériques dans les problèmes advectives. Il est couramment utilisé dans les simulations de transport directionnel tels que la diffusion des polluants fluviaux et l'advection atmosphérique.
- **Paramètres Description**：
    - **nx**：Le nombre de qubits spatiaux détermine la précision de la discrétisation spatiale, avec une valeur par défaut de 4







## Schrödingerization
###  Schrödingerization + Implémentation classique
- **Expressions mathématiques**：$U = \exp(-iHt) = \exp(-i (\eta H_1 + H_2) t)$
- **Description**: En cartographiant les équations différentielles partielles classiques aux équations quantiques de Schrödinger, la simulation quantique est réalisée en tronquant l'espace de moment (R = 4) et les qubits auxiliaires (na = 5), adaptés aux solutions approximatives classiques des problèmes de conduction thermique quantique ou de transport quantique. Après discrétisation, l'opérateur évolutif $\exp(-iHt)$ est obtenu directement par **calcul classique**, par exemple en utilisant la fonction `scipy.linalg.expm`.
- **Paramètres Description**：
    - **R**：Région de troncament, détermine la valeur de troncament maximale pour p, valeur par défaut 4
    - **na**：nombre de qubits auxiliaires, détermine la précision discrète de p, valeur par défaut 5
    - **eps**：Précision de simulation, détermine la précision cible des circuits quantiques, valeur par défaut 0.0001
    - **p**：Point de mesure, détermine le point de mesure pour p à la fin de la ligne, valeur par défaut 0
    - **order**：Condition initiale de lisseur, plus la lisseur est meilleure, plus la convergence est élevée, valeur par défaut 1

###  Schrödingerization+Lie-Trotter
- **Expressions mathématiques**：$U \approx \left( \sum_{k=0}^{N_p-1} U_{1}^{k-N_p/2}\left( \frac{\tau}{R} \right) \otimes |k\rangle \langle k| \right) \left( U_{2}(\tau) \otimes \mathbf{I} \right)$
- **Description**: En utilisant la décomposition de Lie Trotter pour décomposer le Hamiltonien complexe en termes commutatifs, combiné à l'évolution progressive de l'étape de temps dt = 0,05, il convient à la simulation numérique de systèmes multicorps quantiques ou de systèmes quantiques dépendants du temps. L'amélioration de la précision de la discrétisation du temps peut améliorer la précision finale. Parmi eux, $U_1 (t)=\exp (- iH_1t) $ et $U_2 (t)=\exp (- iH_2t) $ sont des simulations hamiltoniennes de sous-matrices, qui peuvent être appliquées aux simulations hamiltoniennes d'opérateurs différentiels.[HJLZ2024](https://doi.org/10.22331/q-2024-12-12-1563)
- **Paramètres Description**：
    - **R**：Région de troncament, détermine la valeur de troncament maximale pour p, valeur par défaut 4
    - **na**：nombre de qubits auxiliaires, détermine la précision discrète de p, valeur par défaut 5
    - **eps**：Précision de simulation, détermine la précision cible des circuits quantiques, valeur par défaut 0.0001
    - **p**：Point de mesure, détermine le point de mesure pour p à la fin de la ligne, valeur par défaut 0
    - **order**：Condition initiale de lisseur, plus la lisseur est meilleure, plus la convergence est élevée, valeur par défaut 1

###  Schrödingerization+Block-encoding
- **Expressions mathématiques**：$U\approx e^{i\phi_{1}(2\widetilde{\Pi} - I)} U_H \prod_{j=1}^{(n-1)/2} \left( e^{i\phi_{2j}(2\Pi - I)} U_H^{\dagger} e^{i\phi_{2j+1}(2\widetilde{\Pi} - I)} U_H \right)$
- **Description**：Représentation du Hamiltonien par la technologie de codage de blocs quantiques, suivie du traitement du signal quantique（[QSP](https://doi.org/10.22331/q-2019-07-12-163)）ou transformation de valeur singulière quantique（[QSVT](https://doi.org/10.1145/3313276.3316366)）obtient des opérateurs d'évolution hamiltoniens.
- **Paramètres Description**：
    - **R**：Région de troncament, détermine la valeur de troncament maximale pour p, valeur par défaut 4
    - **na**：nombre de qubits auxiliaires, détermine la précision discrète de p, valeur par défaut 5
    - **eps**：Précision de simulation, détermine la précision cible des circuits quantiques, valeur par défaut 0.0001
    - **p**：Point de mesure, détermine le point de mesure pour p à la fin de la ligne, valeur par défaut 0
    - **order**：Condition initiale de lisseur, plus la lisseur est meilleure, plus la convergence est élevée, valeur par défaut 1
