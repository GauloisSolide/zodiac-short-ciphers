# Définitions : prior, modèles de clé, $N_{\text{adm}}$

Version 3, 29/12/2026. Document de travail en français ; la note sera en anglais. Les § 12 et 13 sont **retenus par Raph le 29/12/2026**, avant tout comptage ; les § 1 à 11 ne changent que par les renvois signalés.

**Statuts employés.** *Définition* : convention fixée ici. *Hypothèse* : choix à faire valider par Raph. *Vérifié* : démontré ci-dessous et contrôlé par énumération exhaustive sur de petites tailles dans `code/check_definitions.py` (sortie : `definitions/check_definitions.json`). Les valeurs propres au Z13 reposent sur I1 et celles du Z32 sur I2, toutes deux vérifiées par lecture d'image. **Réserve de I1** : aucune image ne résout bien l'intérieur des cercles 5, 7 et 9 du Z13, et leur égalité est la lecture retenue. L'effet d'une autre lecture est donné au § 6.

## 1. Ce qui a été corrigé par rapport au registre

| Point | Constat |
|---|---|
| Modèles A et B du registre | Le « A » de C2 permet les homophones, son « B » les interdit. Deux choix changent à la fois : aucun des deux n'est inclus dans l'autre. Le rapport ×639 500 est à retirer. |
| « 4 égalités de positions » | 4 classes répétées, mais 5 contraintes indépendantes ($n-s=13-8$). |
| Modèle C | Jamais défini. Définition donnée au § 5, retenue par Raph le 29/12/2026. |
| $N_{\text{adm}}$ | N'est l'inverse d'une probabilité a posteriori que sous quatre conditions (§ 7). Sinon, il faut le prior et la vraisemblance. |

## 2. Objets de base

- $\mathcal A$ : les 26 lettres. Un clair est une chaîne $x\in\mathcal A^m$, sans espace ni ponctuation.
- $c=(c_1,\dots,c_n)$ : le chiffré, $n$ positions et $s$ symboles distincts.
- $\pi(c)$ : le **motif**, partition de $\{1,\dots,n\}$ en positions portant le même symbole. On définit $\pi(x)$ de même pour un clair.
- $\mu(c)$ : le **profil**, multiensemble des tailles des classes de $\pi(c)$.
- $\pi\preceq\pi'$ : $\pi$ est plus fine que $\pi'$ (chaque classe de $\pi$ est contenue dans une classe de $\pi'$).
- $n-s$ : nombre de contraintes d'égalité indépendantes. Une classe de taille $r$ en apporte $r-1$.

**Hypothèse M (motif seul).** La forme des symboles n'apporte aucune information : seul $\pi(c)$ compte. Une revendication qui réemploie une clé connue (celle du Z408, par exemple) sort de ce cadre et demande un modèle à clé fixée : c'est le modèle F du § 12.

## 3. Prior sur le clair

Un prior est un couple $(\mathcal X,P)$ : un ensemble fini de clairs $\mathcal X$ et une loi $P$ sur $\mathcal X$. Il est fixé **avant** de regarder quels clairs sont admissibles.

**Unité de compte.** $\mathcal X$ contient des *chaînes distinctes*. Si plusieurs paires (prénom $u$, nom $v$) donnent la même chaîne $uv$, leurs poids s'ajoutent. On distingue donc $N^{\text{str}}$ (chaînes) et $N^{\text{pair}}$ (paires).

| Nom | Définition |
|---|---|
| $P_{\text{unif}}$ | $P(x)=1/\lvert\mathcal X\rvert$ |
| $P_{\text{nom}}$ | $P(x)\propto\sum_{(u,v):\,uv=x}\tilde f(u)\,\tilde g(v)$, avec $\tilde f=\max(f,\delta)$ et $\tilde g=\max(g,\delta)$ |

Ici $f$ et $g$ sont les fréquences du recensement, et $\delta>0$ un plancher déclaré, qui évite de donner une probabilité nulle aux noms dont la fréquence est arrondie à zéro. $P_{\text{nom}}$ suppose prénom et nom indépendants.

- **Longueur.** Sans nulls, $\mathcal X\subset\mathcal A^n$. Avec au plus $q$ nulls, $\mathcal X\subset\bigcup_{m=n-q}^{n}\mathcal A^m$ et $P$ est normalisée sur toutes ces longueurs ensemble.
- **Format.** Initiale, alias, prénom féminin, phrase : ces libertés élargissent $\mathcal X$, pas la clé. Si un revendiquant s'en accorde une, elle est ouverte à *tous* les clairs du même format.
- **Clair hors de $\mathcal X$.** On lui réserve une masse $\varepsilon_0\in[0,1[$, répartie selon une loi de fond déclarée $Q_0$ sur les chaînes. Prendre $\varepsilon_0=0$ revient à supposer que la solution est dans la liste, et il faut l'écrire.

## 4. Modèles A et B : quatre cases

Une clé de déchiffrement est un couple $(\varphi,\tau)$, où $\varphi$ associe une lettre à chaque symbole et $\tau$ est une permutation des positions. Elle produit $x_i=\varphi(c_{\tau(i)})$. Un symbole vaut toujours la même lettre (pas de polyphonie).

Deux choix **indépendants** :

- **homophones** ($h$) : interdits ($h=0$, $\varphi$ injective) ou permis ($h=1$, $\varphi$ quelconque) ;
- **transposition** : lecture directe ($\tau=\mathrm{id}$, lettre A) ou libre ($\tau\in S_n$, lettre B).

| Modèle | Homophones | Transposition | $x$ est admissible si et seulement si | Nom dans le registre (C2) |
|---|---|---|---|---|
| $A_0$ | interdits | aucune | $\pi(x)=\pi(c)$ | — |
| $A_1$ | permis | aucune | $\pi(c)\preceq\pi(x)$ | « A » |
| $B_0$ | interdits | libre | $\mu(x)=\mu(c)$ | « B » |
| $B_1$ | permis | libre | les classes de $\mu(c)$ se regroupent en sommes égales aux effectifs des lettres de $x$ | — |

**Emboîtement (vérifié).** $A_0\subset A_1\subset B_1$ et $A_0\subset B_0\subset B_1$. En revanche $A_1\not\subset B_0$ et $B_0\not\subset A_1$ ; de plus $A_1\cap B_0=A_0$.

**Exemples sur le Z13 (lecture retenue en I1).**

| Chaîne | Lettres distinctes | $A_0$ | $A_1$ | $B_0$ | $B_1$ |
|---|---|---|---|---|---|
| EDDIERESENDES | 6 | non | oui | non | oui |
| EARLEDESERRES | 6 | non | oui | non | oui |
| MARVINMERRILL | 8 | non | non | oui | oui |

**Chiffrés à plus de 26 symboles.** Si $s>26$, aucune $\varphi$ n'est injective, donc $A_0$ et $B_0$ sont vides. C'est le cas du Z32 (29 symboles, sous I2) : seuls $A_1$ et $B_1$ y ont un sens.

## 5. Modèle C (définition retenue par Raph, 29/12/2026)

Le registre annonce un modèle C sans le définir. Définition retenue : **C n'est pas un troisième modèle fixe, c'est la famille qui contient les quatre cases et ajoute les libertés restantes de H1.**

$$C(\theta),\qquad \theta=(h,\;\mathcal T,\;q,\;e)$$

- $h\in\{0,1\}$ : homophones interdits ou permis ;
- $\mathcal T=(\mathcal T_m)_m$, avec $\mathcal T_m\subseteq S_m$ : ensemble *énuméré* des transpositions autorisées ;
- $q$ : nombre maximal de symboles écartés comme nulls ;
- $e$ : nombre maximal de fautes, c'est-à-dire de lettres changées.

**Admissibilité.** $x\in\mathcal A^m$ est admissible sous $C(\theta)$ s'il existe un ensemble $D$ de $n-m\le q$ positions, une permutation $\tau\in\mathcal T_m$ et une application $\varphi$ (injective si $h=0$) définie sur les symboles restants, tels que

$$d_H\big(x,\;\varphi(c'_{\tau(1)})\cdots\varphi(c'_{\tau(m)})\big)\le e,$$

où $c'$ est $c$ privé des positions de $D$ et $d_H$ la distance de Hamming.

**Cas particuliers.** $A_h=C(h,\{\mathrm{id}\},0,0)$ et $B_h=C(h,S,0,0)$. L'ensemble admissible croît avec chacun des quatre paramètres.

**Fixer $\theta$ pour une revendication $r$.** $\theta_r$ se lit dans le texte publié, **avant tout comptage** :

| Ce que fait le revendiquant | Effet sur le modèle |
|---|---|
| Réordonne librement les lettres (anagramme) | $\mathcal T=S$ |
| Applique une route ou une grille | $\mathcal T$ = toutes les variantes du même type, énumérées, y compris celles qu'il dit avoir essayées |
| Donne la même lettre à deux symboles | $h=1$ |
| Ignore $j$ symboles | $q\ge j$ |
| Ajoute un null à la grille, sans écarter de symbole (29/12/2026) | $\mathcal T$ : la place du null fait partie de la grille ; $q$ ne change pas |
| Corrige $j$ lettres | $e\ge j$ |
| Emploie un alias, une initiale, une orthographe rare | élargit $\mathcal X$ pour tous les clairs, pas $\theta$ |

On retient le plus petit $\theta_r$ qui couvre les étapes publiées. Les essais non publiés n'étant pas comptés, $N_{\text{adm}}$ est alors une **borne inférieure**.

**Grille de sensibilité.** Hors revendication : $C(1,S,q,e)$ avec $q,e\in\{0,1\}$. Le point $(0,0)$ est $B_1$.

## 6. Vraisemblance : le coût de la clé

Compter les clairs admissibles ne dit pas ce que coûte la clé. On définit donc une loi de chiffrement, normalisée sur les motifs : $\sum_{\pi}\ell_\theta(\pi\mid x)=1$.

Pour un clair $x$ de longueur $m$, avec $j=n-m\le q$ :

1. **Fautes.** Le nombre $d$ est uniforme sur $\{0,\dots,\min(e,m)\}$, puis les positions et les lettres erronées sont uniformes. On obtient $x'$.
2. **Transposition.** $\tau$ est uniforme sur $\mathcal T_m$.
3. **Homophones.** Chaque lettre dispose de $K$ symboles, tirés uniformément à chaque occurrence. Si $h=0$, $K=1$. Si $h=1$, $K$ suit une loi déclarée $\kappa$, par défaut uniforme sur $\{1,\dots,n\}$.
4. **Nulls.** Les $j$ positions sont uniformes. Chaque null est tiré uniformément parmi les $26K$ symboles et $q$ symboles réservés.

Pour $q=e=0$ et $K$ fixé, en lecture directe, si $\pi(c)\preceq\pi(x)$ :

$$\ell_K(\pi(c)\mid x)=\prod_{a\in x}\frac{K(K-1)\cdots(K-b_a+1)}{K^{\lambda_a}},$$

où $\lambda_a$ est l'effectif de la lettre $a$ dans $x$ et $b_a$ le nombre de symboles distincts qui la représentent. Avec transposition, on prend la moyenne sur $\tau\in\mathcal T$.

**Vérifié.** (i) $\ell_\theta$ est normalisée. (ii) $x$ est admissible au sens du § 5 si et seulement si $\ell_\theta(\pi(c)\mid x)>0$. Les deux énoncés couvrent les nulls et les fautes. L'énumération a porté sur $K=1$ et $K=n$ ; un mélange sur $K$ conserve les deux propriétés.

**Hypothèse H3.** Les lois uniformes ci-dessus et le même $K$ pour toutes les lettres sont des choix de référence, non des faits sur le Zodiac. Tout résultat qui en dépend doit être donné avec une variante de $\kappa$.

### Coût de la transposition libre, homophones interdits

Soit $R(\mu)$ le nombre de partitions des $n$ positions de profil $\mu=(m_1,\dots,m_s)$, et $a_r$ le nombre de classes de taille $r$ :

$$R(\mu)=\frac{n!}{\prod_j m_j!\;\prod_r a_r!}.$$

Le groupe $S_n$ agit transitivement sur ces partitions. Donc, pour tout $x$ admissible sous $B_0$,

$$\ell_{B_0}(\pi(c)\mid x)=\frac{1}{R(\mu(c))},$$

et, si l'on permute au hasard les lettres de chaque clair de $\mathcal X$ (loi nulle $Q_{\text{perm}}$, § 8),

$$\mathbb E_{Q_{\text{perm}}}\big[N_{A_0}\big]=\frac{N_{B_0}}{R(\mu(c))}.$$

Pour le Z13, lecture retenue en I1 et modèle $B_0$ : $R=900\,900$, soit $\log_2 R=19{,}78$ bits.

**Si la lecture retenue est fausse :**

| Cercles 5, 7 et 9 | $s$ | Classes répétées | Contraintes | $R$ |
|---|---|---|---|---|
| identiques (lecture retenue) | 8 | 4 | 5 | 900 900 |
| un seul diffère | 9 | 4 | 4 | 135 135 |
| tous différents | 10 | 3 | 3 | 25 740 |

**Conséquence.** À homophones interdits, un facteur de l'ordre de $R$ entre lecture directe et transposition libre est attendu *quelle que soit la liste de noms*, dans la mesure où l'ordre des lettres y est quelconque. C'est une propriété de la forme du chiffré, pas une découverte sur les noms.

## 7. $N_{\text{adm}}$ et valeur probante

Pour un modèle $M$ et un prior $(\mathcal X,P)$ :

| Quantité | Définition | Répond à |
|---|---|---|
| Nombre admissible | $N_{\text{adm}}(c;M,\mathcal X)=\#\{x\in\mathcal X:\ell_M(\pi(c)\mid x)>0\}$ | Combien de clairs passent ? |
| Masse admissible | $\Pi_{\text{adm}}(c;M,P)=\sum_{x\ \text{admissible}}P(x)$ | Quelle part du prior passe ? |
| Évidence | $Z_M(c)=\sum_{x\in\mathcal X}P(x)\,\ell_M(\pi(c)\mid x)$ | Le modèle prédit-il ce motif ? |
| **Valeur probante** | $V_M(x^*)=\dfrac{(1-\varepsilon_0)\,P(x^*)\,\ell_M(\pi(c)\mid x^*)}{(1-\varepsilon_0)\,Z_M(c)+\varepsilon_0\,Z^0_M(c)}$ | Quelle probabilité reste-t-il à la solution $x^*$ ? |
| Gain | $G_M(x^*)=\log_2\dfrac{\ell_M(\pi(c)\mid x^*)}{Z_M(c)}$ (bits) | Combien le chiffré ajoute-t-il au prior ? |

Ici $Z^0_M(c)=\sum_x Q_0(x)\,\ell_M(\pi(c)\mid x)$. On compte des clairs distincts, jamais des clés : deux clés qui donnent le même clair comptent une fois dans $N_{\text{adm}}$, et leurs probabilités s'ajoutent dans $\ell_M$.

**Quand $N_{\text{adm}}$ suffit.** $V_M(x^*)=1/N_{\text{adm}}$ si les quatre conditions suivantes tiennent :

1. $P$ est uniforme sur $\mathcal X$ ;
2. $\ell_M(\pi(c)\mid\cdot)$ est constante sur les clairs admissibles (vrai pour $A_0$ et $B_0$, faux en général pour $A_1$, $B_1$ et $C$) ;
3. $M$ est tenu pour vrai ;
4. $\varepsilon_0=0$.

Si seule la condition 1 manque, $V_M(x^*)=P(x^*)/\Pi_{\text{adm}}$.

**Où intervient le coût de la clé.** Dans un modèle donné, un coût identique pour tous les clairs admissibles se simplifie : sous $B_0$, $1/R$ disparaît de $V$. On ne doit donc pas diviser encore $1/N_{\text{adm}}$ par $R$. Le coût compte dans deux cas : entre clairs admissibles de coûts différents, et **entre modèles**. Avec des poids déclarés $\rho_M$ :

$$V(x^*)=\frac{\sum_M\rho_M\,(1-\varepsilon_0)\,P(x^*)\,\ell_M(\pi(c)\mid x^*)}{\sum_M\rho_M\big[(1-\varepsilon_0)\,Z_M(c)+\varepsilon_0\,Z^0_M(c)\big]}.$$

**Attention.** $N_{\text{adm}}$ et $\Pi_{\text{adm}}$ croissent avec les libertés du modèle. $V_M(x^*)$ n'est pas monotone en général : la phrase « plus de liberté, donc moins de preuve » n'est démontrée que pour $1/N_{\text{adm}}$ et $P(x^*)/\Pi_{\text{adm}}$, à clair admissible dans les deux modèles.

## 8. Prédiction et comptage

Une **prédiction** est une espérance $\mathbb E_Q[N_{\text{adm}}(c;M,\mathcal X)]$ sous une loi nulle $Q$ qui remplace chaque clair de la liste par une chaîne aléatoire de même longueur. $Q$ doit être nommée :

| Loi | Tirage |
|---|---|
| $Q_{\text{unif}}$ | lettres indépendantes, équiprobables |
| $Q_{\text{iid}}$ | lettres indépendantes, fréquences de la liste |
| $Q_{\text{pos}}$ | lettres indépendantes, fréquences de la liste à chaque position |
| $Q_{\text{perm}}$ | lettres de chaque clair permutées uniformément |

Sous $Q_{\text{unif}}$, pour $\mathcal X\subset\mathcal A^n$ :

$$\mathbb E[N_{A_1}]=\lvert\mathcal X\rvert\,26^{\,s-n},\qquad \mathbb E[N_{A_0}]=\lvert\mathcal X\rvert\,\frac{26\cdot25\cdots(26-s+1)}{26^{\,n}}.$$

**Lien avec la distance d'unicité (C1).** Le solde de C1 est $nD-s\log_2 26$. En posant $nD=n\log_2 26-\log_2\lvert\mathcal X\rvert$, il vaut exactement $-\log_2\mathbb E_{Q_{\text{unif}}}[N_{A_1}]$. C1 et C2 sont donc la même formule, à condition de prendre la **même** redondance. Or C1 emploie une entropie de prose et C2 une liste de noms : les deux tableaux ne se comparent pas en l'état.

## 9. Comparaisons à armes égales

Règle générale : **un seul facteur change à la fois**, à chiffré, $(\mathcal X,P)$, unité de compte et loi $Q$ identiques.

| Comparaison prévue | Forme permise | Forme interdite |
|---|---|---|
| Effet de la transposition | $B_0/A_0$ ou $B_1/A_1$ | $B_0/A_1$ (le ×639 500 du registre) |
| Effet des homophones | $A_1/A_0$ ou $B_1/B_0$ | $B_1/A_0$ présenté comme l'effet d'un seul choix |
| Interaction des deux | les quatre cases ensemble | un seul rapport |
| Effet des nulls ou des fautes | $C(h,\mathcal T,q,e)$ contre $C(h,\mathcal T,0,0)$, avec le même $\mathcal X$ multi-longueurs | $\mathcal X$ élargi d'un seul côté |
| Prédiction contre comptage (R1) | même $M$, même $\mathcal X$, même unité, $Q$ nommée | prédiction sous $A_1$, comptage sous $B_0$ |
| Shannon contre comptage (C1, C2) | même $\mathcal X$ des deux côtés | entropie de prose contre liste de noms |
| Deux listes de noms | $\Pi_{\text{adm}}$, avec mention si l'une contient l'autre | deux $N_{\text{adm}}$ bruts, ou une liste incluse dans l'autre présentée comme confirmation |
| Deux solutions du même chiffré | rapport $P(x_1)\,\ell(x_1)\,/\,P(x_2)\,\ell(x_2)$ sous le modèle commun $\theta_1\vee\theta_2$ et le même $\mathcal X$ | chaque solution sous son propre modèle |
| Z13 contre Z32 | $G$ en bits, ou $\Pi_{\text{adm}}$, sous $h=1$, avec un prior déclaré pour chacun | $N_{\text{adm}}$ bruts ; tout modèle à $h=0$ sans nulls pour le Z32 |
| Clé connue contre clé inconnue (§ 12) | $\mathcal L_F$ et $\mathcal L_M$ sur les mêmes chaînes de symboles ; $\Lambda$ en bits | $N_{\text{adm}}$ de F contre $N_{\text{adm}}$ de A, B ou C |

Le modèle commun $\theta_1\vee\theta_2$ prend le maximum de $h$, $q$ et $e$, et l'union des $\mathcal T$.

**Dénominateur nul ou petit.** Si un compte vaut 0, on donne les comptes et l'espérance sous $Q$, jamais un rapport. Pour un petit compte, le rapport est donné avec son intervalle.

## 10. Passe adverse

### Meilleure objection d'un relecteur

> « Votre modèle C est élastique. C'est vous qui choisissez $\mathcal T$, $q$, $e$ et la liste de noms, donc vous obtenez le $N_{\text{adm}}$ que vous voulez. La transposition libre sur 13 lettres est une caricature : elle ne garde que le profil des lettres, et presque personne ne propose une permutation arbitraire. Conclure que les solutions ne prouvent rien est alors une tautologie. »

### Réponse

**Ce que l'objection a de juste.** $B_0$ et $B_1$ sont des bornes supérieures de la liberté de transposition. Les opposer à quelqu'un qui publie une route précise serait injuste. De plus, l'essentiel de l'écart entre $A_0$ et $B_0$ est le facteur $R(\mu)$, connu avant tout comptage : le présenter comme un résultat empirique serait une erreur.

**Ce qui y répond.**

1. $\theta_r$ vient du texte du revendiquant, pas de nous, et il est fixé avant le comptage. Chaque paramètre renvoie à une étape publiée.
2. On prend le plus petit $\theta_r$ compatible et on ne compte pas les essais non publiés. Pour $N_{\text{adm}}$ et $\Pi_{\text{adm}}$, l'erreur va dans le sens favorable au revendiquant.
3. $S_n$ n'est appliqué qu'aux anagrammes libres. Une route est jugée sur sa famille énumérée.
4. La vraisemblance est normalisée : un modèle plus large répartit la même probabilité sur plus de motifs. Élargir C ne fabrique donc pas gratuitement un résultat entre modèles.
5. La thèse est réfutable : si, sous $\theta_r$, un seul clair porte presque toute la masse $P\,\ell$, la solution est probante et la méthode le dira.

**Ce qui reste ouvert.** « Toutes les variantes du même type » pour une route demande un jugement. Pour chaque revendication, il faudra publier la liste énumérée et refaire le calcul avec une famille plus étroite et une plus large.

### Autres objections

| Objection | Réponse |
|---|---|
| « Le prior décide de tout. » | En partie, oui. D'où deux priors au moins ($P_{\text{unif}}$, $P_{\text{nom}}$) et une variation de $\delta$ et $\varepsilon_0$. Une conclusion qui change de sens entre eux n'est pas publiable comme résultat. |
| « Rien ne dit que le Z13 est un nom. » | Exact : c'est une hypothèse sur $\mathcal X$. $\varepsilon_0$ la rend visible. Avec $\varepsilon_0=0$, tout énoncé commence par « si le clair est dans la liste ». |
| « Vous comptez deux fois la clé. » | Non : voir § 7. Le coût commun se simplifie dans un modèle et n'agit qu'entre modèles ou entre clairs de coûts différents. |
| « Le revendiquant a d'autres preuves. » | Hors du champ. $V$ mesure ce que le *chiffré* apporte. Une preuve extérieure entre dans $P$, à condition d'être indépendante du déchiffrement. |
| « La forme des symboles compte. » | Peut-être : c'est l'hypothèse M, déclarée au § 2. |

## 11. Entrées du registre

Inscrites dans `claims.md` le 29/12/2026 avec l'accord de Raph. Le registre fait foi pour les statuts. H2 et H3 y portent les numéros D7 et D8.

| # | Affirmation | Statut |
|---|---|---|
| D1 | $A_1$ et $B_0$ ne sont pas emboîtés ; $A_1\cap B_0=A_0$ | Vérifiée (preuve et script) |
| D2 | Le Z13 a 4 classes répétées et 5 contraintes indépendantes | Vérifiée, avec la réserve de I1 |
| D3 | $\ell_{B_0}=1/R(\mu)$ et $\mathbb E_{Q_{\text{perm}}}[N_{A_0}]=N_{B_0}/R$ | Identité vérifiée (preuve et script) ; valeur pour le Z13 avec la réserve de I1 |
| D4 | $V=1/N_{\text{adm}}$ sous les quatre conditions du § 7 | Vérifiée (preuve) |
| D5 | $A_0$ et $B_0$ sont vides pour le Z32 | Vérifiée, avec le compte de I2 |
| D6 | L'écart ×639 500 mesure l'effet de la transposition | Réfutée ($B_0$ contre $A_1$) |
| H2 | Définition du modèle C comme famille $C(\theta)$ | Définition retenue par Raph le 29/12/2026 (une convention, pas un fait à vérifier) |
| H3 | Lois uniformes du § 6, même $K$ pour toutes les lettres | À vérifier (choix de référence) |

## 12. Modèle F : clé fixée et étapes énumérées (retenu par Raph, 29/12/2026)

**Pourquoi.** Ziraoui applique la clé du Z340, puis convertit des lettres en chiffres. Il sort donc de l'hypothèse M, et aucun $C(\theta)$ ne le couvre (I12). F garde les mêmes $\mathcal X$, $P$, $N_{\text{adm}}$, $V$ et $G$ que le § 7.

### Définition

- $\Sigma$ : l'alphabet des symboles, de taille $S$. $k:\Sigma\rightharpoonup\mathcal A$ : une clé partielle, publiée **avant** la revendication et indépendamment d'elle.
- $\Omega$ : un ensemble fini et **énuméré** d'options. Une option $\omega$ fixe chaque étape : conversion, fenêtre, transposition, null, faute, lecture finale.
- $f_\omega:\Sigma^n\to\mathcal Y\cup\{\bot\}$ : la chaîne d'étapes. $\bot$ signifie qu'une condition posée par l'auteur échoue (par exemple « trois chiffres distincts et une longueur multiple de 3 » avant le Trifid).
- Un clair de $\mathcal Y$ peut mêler les alphabets : à la place $i$, $W_i$ a 26 lettres, 27 signes (Trifid) ou 10 chiffres.

$$F(k,\Omega):\qquad \mathcal D_F(c)=\{f_\omega(c):\omega\in\Omega\}\setminus\{\bot\},\qquad x\ \text{admissible}\iff x\in\mathcal D_F(c).$$

**Vraisemblance.** $\omega$ est uniforme sur $\Omega_x$, les options capables de produire $x$, puis $c$ est uniforme sur les chiffrés qui donnent $x$ :

$$\mathcal L_F(c\mid x)=\frac1{|\Omega_x|}\sum_{\omega\in\Omega_x}\frac{\mathbf 1[f_\omega(c)=x]}{|f_\omega^{-1}(x)|}.$$

**Vérifié** par preuve et par script sur de petites tailles : $\sum_c\mathcal L_F(c\mid x)=1$, et $x$ est admissible si et seulement si $\mathcal L_F(c\mid x)>0$. Les lois uniformes sont des choix de référence, comme en H3. $\mathcal X$ est limité aux clairs que la clé peut écrire ($\Omega_x\ne\emptyset$).

### Comparer F aux modèles A, B et C

F observe les symboles, les autres modèles seulement leur motif. On les ramène à la même observation. L'hypothèse M dit que, à motif donné, tous les étiquetages se valent. Pour $n\le S$, avec $(S)_s=S(S-1)\cdots(S-s+1)$ :

$$\mathcal L_M(c\mid x)=\frac{\ell_M(\pi(c)\mid x)}{(S)_s}.$$

Le facteur $1/(S)_s$ ne dépend pas de $x$. **Rien ne change donc pour A, B et C** : $N_{\text{adm}}$, $\Pi_{\text{adm}}$, $V$ et $G$ restent ceux du § 7. Il n'agit que dans la formule entre modèles, où l'on remplace $\ell$ par $\mathcal L$ partout. $\Sigma$ est la réunion des symboles des quatre chiffrés, comptée par script.

**Lien exact (vérifié).** Soit $k_0$ une clé où chaque lettre a $K$ symboles, donc $S=26K$. En lecture directe, la moyenne de $\mathcal L_{F(k_0\circ\sigma)}$ sur toutes les permutations $\sigma$ de $\Sigma$ vaut $\ell_K(\pi(c)\mid x)/(S)_s$. Autrement dit, $A_1$ à $K$ fixé est le modèle à clé fixée **dont on a perdu la clé**. *Preuve* : la part des $\sigma$ qui lisent $x$ est $\prod_a (K)_{b_a}/(S)_s$, et chaque occurrence apporte $1/K$ ; on retrouve $\ell_K$.

**Emboîtement (vérifié).** Si $\Omega$ ne contient que des transpositions $\mathcal T$, alors $F(k,\mathcal T)\subset C(1,\mathcal T,0,0)$.

### Unité commune des libertés

Pour **tout** modèle, soit $\mathcal D_M(c)$ l'ensemble des clairs que la méthode peut tirer de $c$. On définit

$$\Lambda_M(c)=\log_2|\mathcal D_M(c)|\ \text{(bits)},\qquad \mathbb E_{Q_{\text{unif}}}[N_{\text{adm}}]=\sum_m\frac{|\mathcal X_m|\,|\mathcal D_{M,m}(c)|}{\prod_{i\le m}|W_i|}.$$

- C'est la prédiction du § 8, étendue à F. Pour $A_1$, $\Lambda=s\log_2 26$ : on retrouve la formule de C1.
- **Solde** : $-\log_2\mathbb E_{Q_{\text{unif}}}[N_{\text{adm}}]$. Positif, il dit qu'un clair convaincant serait rare par hasard ; négatif, qu'on en attend plusieurs.
- Le coût d'une étape est la hausse de $\Lambda$ quand on l'ouvre. Il dépend de l'ordre d'ouverture, qui sera celui du texte de l'auteur.
- Deux options qui donnent le même clair comptent une fois.

### Précautions propres à F

1. **Un petit $N_{\text{adm}}$ ne prouve rien ici.** La clé étant fixée, peu de clairs sont atteignables, et le seul retenu peut obtenir $V_F=1$ si $\varepsilon_0=0$. On ne publie donc jamais $N_{\text{adm}}$ ou $V_F$ seuls. On donne $\Lambda$, le solde, et $V$ entre modèles avec des poids $\rho$ déclarés sur F, sur $A_1$ ou $C$, et sur $M_\emptyset$.
2. **$M_\emptyset$** : le chiffré est sans rapport avec la clé ni avec $x$, $\mathcal L_\emptyset(c\mid x)=S^{-n}$.
3. **Taux du hasard.** $H_F=\Pr_{Q_{\text{clé}}}[\mathcal D_F(c)\cap\mathcal X\ne\emptyset]$, où $Q_{\text{clé}}$ garde le chiffré et redistribue au hasard les lettres de la clé entre ses symboles. $H_F$ compte la chance de franchir les conditions, que $\Lambda$ ignore. Il faut le donner : c'est un argument réel de l'auteur (post-81492).
4. **Z13 et Z32 ensemble.** Les options communes (clé, règle lettre-chiffre) sont fixées une seule fois : $\Omega_{13,32}\subset\Omega_{13}\times\Omega_{32}$. On donne les deux résultats séparés et le résultat joint.

### Passe adverse

| Objection | Réponse |
|---|---|
| Ziraoui : « Un modèle écrit pour moi seul est fait pour me condamner. » | F s'applique à toute clé réemployée, et il est écrit avant tout comptage. $\Lambda$ se calcule de la même façon pour les trois auteurs. Le solde peut lui être favorable : une clé fixée retire les $s\log_2 26$ bits de liberté de $A_1$. |
| Ziraoui : « Ma clé n'est pas un choix. » | Accordé dans le réglage étroit, où seule la clé du Z340 est admise. |
| Relecteur : « La liste $\Omega$ décide de tout. » | En partie vrai. D'où deux réglages publiés, et une conclusion seulement si elle tient dans les deux. |
| Relecteur : « $Q_{\text{unif}}$ n'est pas de l'anglais. » | Exact. Le solde est une référence ; $Q_{\text{iid}}$ et $Q_{\text{perm}}$ sont à donner en parallèle pour les parties en lettres. |

## 13. Réglages des trois auteurs (figés par Raph le 29/12/2026, avant tout comptage)

**Fichier qui fait foi : `definitions/claims_settings.json`**, que les scripts de calcul devront lire. Il est figé depuis l'accord de Raph, SHA-256 `53fbaa769b9d96e68cb8ecd9d35a9c7818cc16f18bb64badd3a849d536690c68`. Tout changement ultérieur porte une date et un motif, et ne peut pas s'appuyer sur un résultat. Sources et emplacements : `releves/libertes-ziraoui-baber-foxon.md`.

- **Étroit** : la méthode publiée, avec ses propres paramètres de clé laissés libres, et les options que l'auteur dit avoir essayées.
- **Large** : en plus, les variantes du même type pour chaque choix de méthode.

### Baber et Foxon, famille C

| | $h$ | $q$ | $e$ | $\mathcal T$ étroit | $\mathcal T$ large |
|---|---|---|---|---|---|
| Baber Z13 | 0 | 0 | 0 | grille 2 × 7, null ajouté en fin de ligne 1, ligne 2 inversée, tous les ordres de colonnes | null dans l'une des 14 cases ; ligne 2 inversée ou non |
| Baber Z32 | 1 | 0 | 0 | {id} | {id} |
| Foxon Z32 | 1 | 0 | 2 | {id, son ordre} | id ; décalages de 0 à 16, quatre coins, deux sens |

### Ziraoui, modèle F

| Étape | Z13 étroit | Z13 large |
|---|---|---|
| Clé | Z340 | Z340 ou Z408 |
| Lettre → chiffre | unité du rang | aussi : rang inversé, somme des chiffres (variantes citées par Foxon, p. 4) |
| Signes du zodiaque | ⑧ = 4 ; ⟂ = 1 ou 6 | aussi : ⟂ lu comme le ⊥ de la clé |
| Écarts | aucun, ou absolus | aussi : différences modulo 10, dans les deux sens |
| Trifid | six affectations, groupes successifs | aussi : lecture en colonnes |
| Lecture finale | telle quelle, dernière lettre ignorée, deux erreurs publiées | une lettre quelconque ignorée ou changée |

| Étape | Z32 étroit | Z32 large |
|---|---|---|
| Clé et chiffres | comme au Z13 | comme au Z13 |
| Symboles hors clé | nulls | nulls ou chiffres du zodiaque, comme il le fait au Z13 |
| Triangles | aucun changement, ou ▲ lu ◬ | chaque triangle peut être lu comme un autre |
| Fenêtre de coordonnées | 10 chiffres de suite, nulls sautés, tout départ, deux sens, deux ordres | 6, 8 ou 10 chiffres ; nulls sautés ou non |
| Condition | latitude 44 ± 3, longitude 60 ± 3 (post-81505) | toute la carte |
| Lettres restantes | anagramme libre | anagramme libre |

**La règle « nulls sautés » vient de son texte.** Il dit trouver deux suites de coordonnées dans sa zone, plus une à l'envers. Notre script retrouve exactement deux suites en avant et une à l'envers quand les nulls sont sautés.

### Textes ambigus : variantes à tester

| Revendication | Ambiguïté | Variantes |
|---|---|---|
| Ziraoui Z13 | R final : remplissage ou erreur | les deux sont dans le réglage étroit |
| Ziraoui Z13 | « trois symboles » avant le Trifid | exactement trois (retenu) ou au plus trois |
| Ziraoui Z32 | première version par grille 4 × 5, remplacée ensuite | anagramme libre (retenue), et grille seule en parallèle |
| Ziraoui Z32 | lieu convaincant | école à moins de 800 m (post-4803), ou tout lieu de la zone |
| Baber Z13 | rôle des mots-clés | tous les ordres (retenu), et seulement ceux d'une liste de mots déclarée |
| Baber Z13 | format du nom | prénom + nom, puis les quatre formats du chapitre 10 |
| Baber Z32 | RADIAN ou RADIANS | les deux, à 32 lettres |
| Foxon Z32 | coordonnées ou nom de lieu | coordonnées (étroit), noms de lieu ajoutés (large) |
| Tous, Z13 | cercles 5, 7 et 9 (réserve de I1) | trois lectures ; F n'est défini que pour la lecture retenue |

### Listes de clairs à fermer avant le comptage

Ces listes n'existent pas encore. Chacune doit venir d'une source nommée et être déposée, avec son SHA-256, avant le premier calcul.

1. **Noms et alias de suspects**, pour Ziraoui : liste publiée avant janvier 2021 par une source autre que lui.
2. **Dictionnaire et modèle de langue**, pour les phrases. Un clair compte comme aussi convaincant que celui de l'auteur si $P(x)\ge P(x^*)$ sous ce modèle.
3. **Nombres et formulations** « radians et inches », communs à Baber et à Foxon.
4. **Écoles et lieux de la carte**, pour les coordonnées et les noms de lieu. Le modèle géomagnétique et son année manquent dans le texte de Ziraoui.

Deux solutions du même chiffré se comparent sur la **réunion** de leurs listes (§ 9).

**Contrôle de couverture (script).** Le chemin publié de chaque auteur est une option de son réglage étroit. `python3 code/check_fixed_key.py` le vérifie et écrit `definitions/check_fixed_key.json`. Il ne compte rien sur les vrais chiffrés.

### Entrées du registre, inscrites le 29/12/2026

| # | Affirmation | Statut |
|---|---|---|
| D9 | Modèle F : clé fixée et options énumérées, pour toute revendication qui réemploie une clé | Définition (une convention) |
| D10 | En lecture directe, le modèle à motif avec $K$ symboles par lettre est la moyenne du modèle à clé fixée sur tous les étiquetages des symboles | Vérifiée (preuve et script) |
| D11 | $\mathbb E_{Q_{\text{unif}}}[N_{\text{adm}}]$ se calcule pour tout modèle à partir de $\Lambda_M$ ; pour $A_1$, $\Lambda=s\log_2 26$ | Vérifiée (preuve et script) |
| I4 | Z340 : 63 symboles, recomptés sur la clé publiée | Vérifiée (arXiv 2403.17350, fig. 44 ; `data/z340_key.csv`) |
| I13 | La clé du Z340 appliquée par Ziraoui concorde avec la clé publiée, sur tous les symboles qu'il lit | Vérifiée par script, sous l'identification du G du Z32 avec le signe en forme de 6 de la figure 44 |
