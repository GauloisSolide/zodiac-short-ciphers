# Definitions: prior, key models, $N_{\text{adm}}$

English translation of `definitions.fr.md`, for readers. The French file is the working version: if the two differ, the French one prevails. It is a working document, written before the counts and left as it was, so some passages speak of steps that have since been taken. The paper restates the definitions that it uses.

"Raph" is the author of the paper. Labels such as I1, C2, H1 or R1 are lines of the working register (`claims.md`), which is not included. In short: I1, equal positions in Z13; I2, number of symbols of Z13 and Z32; I12, Ziraoui's two readings fall outside the family $C(\theta)$; C1, estimate from the unicity distance; C2, first counts on lists of names; H1, the thesis of the paper; R1, a refuted statement that set a prediction against a count under two different models.

Version 3, 29 December 2026. Sections 12 and 13 were **adopted by Raph on 29 December 2026**, before any count; Sections 1 to 11 change only in the cross-references indicated.

**Statuses used.** *Definition*: a convention fixed here. *Assumption*: a choice to be approved by Raph. *Verified*: proved below and checked by exhaustive enumeration on small sizes in `code/check_definitions.py` (output: `definitions/check_definitions.json`). The values specific to Z13 rest on I1 and those of Z32 on I2, both verified by reading the images. **Reservation on I1**: no image resolves the inside of circles 5, 7 and 9 of Z13 well, and their equality is the reading retained. The effect of another reading is given in Section 6.

## 1. What was corrected with respect to the register

| Point | Finding |
|---|---|
| Models A and B of the register | The "A" of C2 allows homophones, its "B" forbids them. Two choices change at once: neither model is included in the other. The ratio ×639,500 must be withdrawn. |
| "4 equalities of positions" | 4 repeated classes, but 5 independent constraints ($n-s=13-8$). |
| Model C | Never defined. Definition given in Section 5, adopted by Raph on 29 December 2026. |
| $N_{\text{adm}}$ | Is the inverse of a posterior probability only under four conditions (Section 7). Otherwise, the prior and the likelihood are needed. |

## 2. Basic objects

- $\mathcal A$: the 26 letters. A plaintext is a string $x\in\mathcal A^m$, without spaces or punctuation.
- $c=(c_1,\dots,c_n)$: the cipher, with $n$ positions and $s$ distinct symbols.
- $\pi(c)$: the **pattern**, the partition of $\{1,\dots,n\}$ into positions that carry the same symbol. $\pi(x)$ is defined in the same way for a plaintext.
- $\mu(c)$: the **profile**, the multiset of the sizes of the classes of $\pi(c)$.
- $\pi\preceq\pi'$: $\pi$ is finer than $\pi'$ (each class of $\pi$ is contained in a class of $\pi'$).
- $n-s$: the number of independent equality constraints. A class of size $r$ brings $r-1$ of them.

**Assumption M (pattern only).** The shape of the symbols carries no information: only $\pi(c)$ counts. A claim that reuses a known key (that of Z408, for example) falls outside this framework and requires a model with a fixed key: this is model F of Section 12.

## 3. Prior on the plaintext

A prior is a pair $(\mathcal X,P)$: a finite set of plaintexts $\mathcal X$ and a distribution $P$ on $\mathcal X$. It is fixed **before** looking at which plaintexts are admissible.

**Unit of count.** $\mathcal X$ contains *distinct strings*. If several pairs (first name $u$, surname $v$) give the same string $uv$, their weights add up. We therefore distinguish $N^{\text{str}}$ (strings) from $N^{\text{pair}}$ (pairs).

| Name | Definition |
|---|---|
| $P_{\text{unif}}$ | $P(x)=1/\lvert\mathcal X\rvert$ |
| $P_{\text{nom}}$ | $P(x)\propto\sum_{(u,v):\,uv=x}\tilde f(u)\,\tilde g(v)$, with $\tilde f=\max(f,\delta)$ and $\tilde g=\max(g,\delta)$ |

Here $f$ and $g$ are the census frequencies, and $\delta>0$ is a declared floor, which avoids giving zero probability to names whose frequency is rounded to zero. $P_{\text{nom}}$ (the name prior) assumes that first name and surname are independent.

- **Length.** Without nulls, $\mathcal X\subset\mathcal A^n$. With at most $q$ nulls, $\mathcal X\subset\bigcup_{m=n-q}^{n}\mathcal A^m$ and $P$ is normalised over all these lengths together.
- **Format.** Initial, alias, female first name, phrase: these freedoms enlarge $\mathcal X$, not the key. If a claimant takes one of them, it is open to *all* plaintexts of the same format.
- **Plaintext outside $\mathcal X$.** A mass $\varepsilon_0\in[0,1[$ is reserved for it, spread according to a declared background distribution $Q_0$ on strings. Taking $\varepsilon_0=0$ amounts to assuming that the solution is in the list, and this must be written.

## 4. Models A and B: four cells

A decipherment key is a pair $(\varphi,\tau)$, where $\varphi$ assigns a letter to each symbol and $\tau$ is a permutation of the positions. It produces $x_i=\varphi(c_{\tau(i)})$. A symbol always stands for the same letter (no polyphony).

Two **independent** choices:

- **homophones** ($h$): forbidden ($h=0$, $\varphi$ injective) or allowed ($h=1$, any $\varphi$);
- **transposition**: direct reading ($\tau=\mathrm{id}$, letter A) or free ($\tau\in S_n$, letter B).

| Model | Homophones | Transposition | $x$ is admissible if and only if | Name in the register (C2) |
|---|---|---|---|---|
| $A_0$ | forbidden | none | $\pi(x)=\pi(c)$ | — |
| $A_1$ | allowed | none | $\pi(c)\preceq\pi(x)$ | "A" |
| $B_0$ | forbidden | free | $\mu(x)=\mu(c)$ | "B" |
| $B_1$ | allowed | free | the classes of $\mu(c)$ can be grouped into sums equal to the letter counts of $x$ | — |

**Nesting (verified).** $A_0\subset A_1\subset B_1$ and $A_0\subset B_0\subset B_1$. On the other hand $A_1\not\subset B_0$ and $B_0\not\subset A_1$; moreover $A_1\cap B_0=A_0$.

**Examples on Z13 (reading retained in I1).**

| String | Distinct letters | $A_0$ | $A_1$ | $B_0$ | $B_1$ |
|---|---|---|---|---|---|
| EDDIERESENDES | 6 | no | yes | no | yes |
| EARLEDESERRES | 6 | no | yes | no | yes |
| MARVINMERRILL | 8 | no | no | yes | yes |

**Ciphers with more than 26 symbols.** If $s>26$, no $\varphi$ is injective, so $A_0$ and $B_0$ are empty. This is the case of Z32 (29 symbols, under I2): only $A_1$ and $B_1$ have a meaning there.

## 5. Model C (definition adopted by Raph, 29 December 2026)

The register announces a model C without defining it. Definition adopted: **C is not a third fixed model, it is the family that contains the four cells and adds the remaining freedoms of H1.**

$$C(\theta),\qquad \theta=(h,\;\mathcal T,\;q,\;e)$$

- $h\in\{0,1\}$: homophones forbidden or allowed;
- $\mathcal T=(\mathcal T_m)_m$, with $\mathcal T_m\subseteq S_m$: an *enumerated* set of allowed transpositions;
- $q$: maximum number of symbols set aside as nulls;
- $e$: maximum number of errors, that is, of changed letters.

**Admissibility.** $x\in\mathcal A^m$ is admissible under $C(\theta)$ if there are a set $D$ of $n-m\le q$ positions, a permutation $\tau\in\mathcal T_m$ and a map $\varphi$ (injective if $h=0$) defined on the remaining symbols, such that

$$d_H\big(x,\;\varphi(c'_{\tau(1)})\cdots\varphi(c'_{\tau(m)})\big)\le e,$$

where $c'$ is $c$ without the positions of $D$ and $d_H$ is the Hamming distance.

**Special cases.** $A_h=C(h,\{\mathrm{id}\},0,0)$ and $B_h=C(h,S,0,0)$. The admissible set grows with each of the four parameters.

**Setting $\theta$ for a claim $r$.** $\theta_r$ is read in the published text, **before any count**:

| What the claimant does | Effect on the model |
|---|---|
| Reorders the letters freely (anagram) | $\mathcal T=S$ |
| Applies a route or a grid | $\mathcal T$ = all variants of the same type, enumerated, including those that the claimant reports having tried |
| Gives the same letter to two symbols | $h=1$ |
| Ignores $j$ symbols | $q\ge j$ |
| Adds a null to the grid, without setting aside a symbol (29 December 2026) | $\mathcal T$: the place of the null is part of the grid; $q$ does not change |
| Corrects $j$ letters | $e\ge j$ |
| Uses an alias, an initial, a rare spelling | enlarges $\mathcal X$ for all plaintexts, not $\theta$ |

The smallest $\theta_r$ that covers the published steps is retained. Since unpublished trials are not counted, $N_{\text{adm}}$ is then a **lower bound**.

**Sensitivity grid.** Apart from any claim: $C(1,S,q,e)$ with $q,e\in\{0,1\}$. The point $(0,0)$ is $B_1$.

## 6. Likelihood: the cost of the key

Counting admissible plaintexts does not say what the key costs. We therefore define an enciphering distribution, normalised over patterns: $\sum_{\pi}\ell_\theta(\pi\mid x)=1$.

For a plaintext $x$ of length $m$, with $j=n-m\le q$:

1. **Errors.** The number $d$ is uniform on $\{0,\dots,\min(e,m)\}$, then the positions and the wrong letters are uniform. This gives $x'$.
2. **Transposition.** $\tau$ is uniform on $\mathcal T_m$.
3. **Homophones.** Each letter has $K$ symbols, drawn uniformly at each occurrence. If $h=0$, $K=1$. If $h=1$, $K$ follows a declared distribution $\kappa$, by default uniform on $\{1,\dots,n\}$.
4. **Nulls.** The $j$ positions are uniform. Each null is drawn uniformly among the $26K$ symbols and $q$ reserved symbols.

For $q=e=0$ and $K$ fixed, in direct reading, if $\pi(c)\preceq\pi(x)$:

$$\ell_K(\pi(c)\mid x)=\prod_{a\in x}\frac{K(K-1)\cdots(K-b_a+1)}{K^{\lambda_a}},$$

where $\lambda_a$ is the number of occurrences of the letter $a$ in $x$ and $b_a$ the number of distinct symbols that represent it. With transposition, take the average over $\tau\in\mathcal T$.

**Verified.** (i) $\ell_\theta$ is normalised. (ii) $x$ is admissible in the sense of Section 5 if and only if $\ell_\theta(\pi(c)\mid x)>0$. Both statements cover nulls and errors. The enumeration covered $K=1$ and $K=n$; a mixture over $K$ keeps both properties.

**Assumption H3.** The uniform distributions above and the same $K$ for all letters are reference choices, not facts about the Zodiac. Any result that depends on them must be given with a variant of $\kappa$.

### Cost of free transposition, homophones forbidden

Let $R(\mu)$ be the number of partitions of the $n$ positions with profile $\mu=(m_1,\dots,m_s)$, and $a_r$ the number of classes of size $r$:

$$R(\mu)=\frac{n!}{\prod_j m_j!\;\prod_r a_r!}.$$

The group $S_n$ acts transitively on these partitions. Hence, for every $x$ admissible under $B_0$,

$$\ell_{B_0}(\pi(c)\mid x)=\frac{1}{R(\mu(c))},$$

and, if the letters of each plaintext of $\mathcal X$ are permuted at random (null distribution $Q_{\text{perm}}$, Section 8),

$$\mathbb E_{Q_{\text{perm}}}\big[N_{A_0}\big]=\frac{N_{B_0}}{R(\mu(c))}.$$

For Z13, with the reading retained in I1 and model $B_0$: $R=900{,}900$, or $\log_2 R=19.78$ bits.

**If the reading retained is wrong:**

| Circles 5, 7 and 9 | $s$ | Repeated classes | Constraints | $R$ |
|---|---|---|---|---|
| identical (reading retained) | 8 | 4 | 5 | 900,900 |
| only one differs | 9 | 4 | 4 | 135,135 |
| all different | 10 | 3 | 3 | 25,740 |

**Consequence.** With homophones forbidden, a factor of the order of $R$ between direct reading and free transposition is expected *whatever the list of names*, in so far as the order of the letters in it is arbitrary. It is a property of the shape of the cipher, not a discovery about names.

## 7. $N_{\text{adm}}$ and evidential value

For a model $M$ and a prior $(\mathcal X,P)$:

| Quantity | Definition | Question it answers |
|---|---|---|
| Admissible number | $N_{\text{adm}}(c;M,\mathcal X)=\#\{x\in\mathcal X:\ell_M(\pi(c)\mid x)>0\}$ | How many plaintexts pass? |
| Admissible mass | $\Pi_{\text{adm}}(c;M,P)=\sum_{x\ \text{admissible}}P(x)$ | What share of the prior passes? |
| Evidence | $Z_M(c)=\sum_{x\in\mathcal X}P(x)\,\ell_M(\pi(c)\mid x)$ | Does the model predict this pattern? |
| **Evidential value** | $V_M(x^*)=\dfrac{(1-\varepsilon_0)\,P(x^*)\,\ell_M(\pi(c)\mid x^*)}{(1-\varepsilon_0)\,Z_M(c)+\varepsilon_0\,Z^0_M(c)}$ | What probability is left to the solution $x^*$? |
| Gain | $G_M(x^*)=\log_2\dfrac{\ell_M(\pi(c)\mid x^*)}{Z_M(c)}$ (bits) | How much does the cipher add to the prior? |

Here $Z^0_M(c)=\sum_x Q_0(x)\,\ell_M(\pi(c)\mid x)$. We count distinct plaintexts, never keys: two keys that give the same plaintext count once in $N_{\text{adm}}$, and their probabilities add up in $\ell_M$.

**When $N_{\text{adm}}$ is enough.** $V_M(x^*)=1/N_{\text{adm}}$ if the following four conditions hold:

1. $P$ is uniform on $\mathcal X$;
2. $\ell_M(\pi(c)\mid\cdot)$ is constant on the admissible plaintexts (true for $A_0$ and $B_0$, false in general for $A_1$, $B_1$ and $C$);
3. $M$ is taken to be true;
4. $\varepsilon_0=0$.

If only condition 1 fails, $V_M(x^*)=P(x^*)/\Pi_{\text{adm}}$.

**Where the cost of the key comes in.** Within a given model, a cost that is the same for all admissible plaintexts cancels out: under $B_0$, $1/R$ disappears from $V$. So $1/N_{\text{adm}}$ must not be divided again by $R$. The cost counts in two cases: between admissible plaintexts with different costs, and **between models**. With declared weights $\rho_M$:

$$V(x^*)=\frac{\sum_M\rho_M\,(1-\varepsilon_0)\,P(x^*)\,\ell_M(\pi(c)\mid x^*)}{\sum_M\rho_M\big[(1-\varepsilon_0)\,Z_M(c)+\varepsilon_0\,Z^0_M(c)\big]}.$$

**Caution.** $N_{\text{adm}}$ and $\Pi_{\text{adm}}$ grow with the freedoms of the model. $V_M(x^*)$ is not monotone in general: the sentence "more freedom, therefore less evidence" is proved only for $1/N_{\text{adm}}$ and $P(x^*)/\Pi_{\text{adm}}$, for a plaintext admissible in both models.

## 8. Prediction and count

A **prediction** is an expectation $\mathbb E_Q[N_{\text{adm}}(c;M,\mathcal X)]$ under a null distribution $Q$ that replaces each plaintext of the list by a random string of the same length. $Q$ must be named:

| Distribution | Draw |
|---|---|
| $Q_{\text{unif}}$ | independent letters, equally likely |
| $Q_{\text{iid}}$ | independent letters, frequencies of the list |
| $Q_{\text{pos}}$ | independent letters, frequencies of the list at each position |
| $Q_{\text{perm}}$ | letters of each plaintext permuted uniformly |

Under $Q_{\text{unif}}$, for $\mathcal X\subset\mathcal A^n$:

$$\mathbb E[N_{A_1}]=\lvert\mathcal X\rvert\,26^{\,s-n},\qquad \mathbb E[N_{A_0}]=\lvert\mathcal X\rvert\,\frac{26\cdot25\cdots(26-s+1)}{26^{\,n}}.$$

**Link with the unicity distance (C1).** The balance of C1 is $nD-s\log_2 26$. Setting $nD=n\log_2 26-\log_2\lvert\mathcal X\rvert$, it is exactly $-\log_2\mathbb E_{Q_{\text{unif}}}[N_{A_1}]$. C1 and C2 are therefore the same formula, provided that the **same** redundancy is taken. But C1 uses an entropy of prose and C2 a list of names: the two tables cannot be compared as they stand.

## 9. Like-for-like comparisons

General rule: **only one factor changes at a time**, with the same cipher, $(\mathcal X,P)$, unit of count and distribution $Q$.

| Planned comparison | Form allowed | Form forbidden |
|---|---|---|
| Effect of transposition | $B_0/A_0$ or $B_1/A_1$ | $B_0/A_1$ (the ×639,500 of the register) |
| Effect of homophones | $A_1/A_0$ or $B_1/B_0$ | $B_1/A_0$ presented as the effect of a single choice |
| Interaction of the two | the four cells together | a single ratio |
| Effect of nulls or errors | $C(h,\mathcal T,q,e)$ against $C(h,\mathcal T,0,0)$, with the same multi-length $\mathcal X$ | $\mathcal X$ enlarged on one side only |
| Prediction against count (R1) | same $M$, same $\mathcal X$, same unit, $Q$ named | prediction under $A_1$, count under $B_0$ |
| Shannon against count (C1, C2) | same $\mathcal X$ on both sides | entropy of prose against list of names |
| Two lists of names | $\Pi_{\text{adm}}$, saying so if one contains the other | two raw $N_{\text{adm}}$, or a list included in the other presented as confirmation |
| Two solutions of the same cipher | ratio $P(x_1)\,\ell(x_1)\,/\,P(x_2)\,\ell(x_2)$ under the common model $\theta_1\vee\theta_2$ and the same $\mathcal X$ | each solution under its own model |
| Z13 against Z32 | $G$ in bits, or $\Pi_{\text{adm}}$, under $h=1$, with a declared prior for each | raw $N_{\text{adm}}$; any model with $h=0$ without nulls for Z32 |
| Known key against unknown key (Section 12) | $\mathcal L_F$ and $\mathcal L_M$ on the same strings of symbols; $\Lambda$ in bits | $N_{\text{adm}}$ of F against $N_{\text{adm}}$ of A, B or C |

The common model $\theta_1\vee\theta_2$ takes the maximum of $h$, $q$ and $e$, and the union of the $\mathcal T$.

**Zero or small denominator.** If a count is 0, give the counts and the expectation under $Q$, never a ratio. For a small count, the ratio is given with its interval.

## 10. Adverse pass

### Best objection of a reviewer

> "Your model C is elastic. You are the ones who choose $\mathcal T$, $q$, $e$ and the list of names, so you get the $N_{\text{adm}}$ that you want. Free transposition on 13 letters is a caricature: it keeps only the profile of the letters, and hardly anyone proposes an arbitrary permutation. To conclude that the solutions prove nothing is then a tautology."

### Reply

**What is right in the objection.** $B_0$ and $B_1$ are upper bounds on the freedom of transposition. To hold them against someone who publishes a precise route would be unfair. Moreover, most of the gap between $A_0$ and $B_0$ is the factor $R(\mu)$, known before any count: to present it as an empirical result would be an error.

**What answers it.**

1. $\theta_r$ comes from the claimant's text, not from us, and it is fixed before the count. Each parameter refers to a published step.
2. We take the smallest compatible $\theta_r$ and do not count unpublished trials. For $N_{\text{adm}}$ and $\Pi_{\text{adm}}$, the error goes in the direction that favours the claimant.
3. $S_n$ is applied only to free anagrams. A route is judged on its enumerated family.
4. The likelihood is normalised: a wider model spreads the same probability over more patterns. Widening C therefore does not manufacture a result between models at no cost.
5. The thesis can be refuted: if, under $\theta_r$, a single plaintext carries almost all the mass $P\,\ell$, the solution is convincing evidence and the method will say so.

**What remains open.** "All variants of the same type" for a route requires judgement. For each claim, the enumerated list will have to be published and the computation repeated with a narrower family and a wider one.

### Other objections

| Objection | Reply |
|---|---|
| "The prior decides everything." | In part, yes. Hence at least two priors ($P_{\text{unif}}$, $P_{\text{nom}}$) and a variation of $\delta$ and $\varepsilon_0$. A conclusion that changes direction between them cannot be published as a result. |
| "Nothing says that Z13 is a name." | Correct: it is an assumption on $\mathcal X$. $\varepsilon_0$ makes it visible. With $\varepsilon_0=0$, every statement begins with "if the plaintext is in the list". |
| "You count the key twice." | No: see Section 7. The common cost cancels out within a model and acts only between models or between plaintexts with different costs. |
| "The claimant has other evidence." | Outside the scope. $V$ measures what the *cipher* contributes. External evidence enters $P$, provided that it is independent of the decipherment. |
| "The shape of the symbols counts." | Perhaps: this is assumption M, declared in Section 2. |

## 11. Entries of the register

Entered in `claims.md` on 29 December 2026 with Raph's agreement. The register is authoritative for the statuses. H2 and H3 are numbered D7 and D8 there.

| # | Statement | Status |
|---|---|---|
| D1 | $A_1$ and $B_0$ are not nested; $A_1\cap B_0=A_0$ | Verified (proof and script) |
| D2 | Z13 has 4 repeated classes and 5 independent constraints | Verified, with the reservation of I1 |
| D3 | $\ell_{B_0}=1/R(\mu)$ and $\mathbb E_{Q_{\text{perm}}}[N_{A_0}]=N_{B_0}/R$ | Identity verified (proof and script); value for Z13 with the reservation of I1 |
| D4 | $V=1/N_{\text{adm}}$ under the four conditions of Section 7 | Verified (proof) |
| D5 | $A_0$ and $B_0$ are empty for Z32 | Verified, with the count of I2 |
| D6 | The gap ×639,500 measures the effect of transposition | Refuted ($B_0$ against $A_1$) |
| H2 | Definition of model C as the family $C(\theta)$ | Definition adopted by Raph on 29 December 2026 (a convention, not a fact to be verified) |
| H3 | Uniform distributions of Section 6, same $K$ for all letters | To be verified (reference choice) |

## 12. Model F: fixed key and enumerated steps (adopted by Raph, 29 December 2026)

**Why.** Ziraoui applies the key of Z340, then converts letters into digits. This falls outside assumption M, and no $C(\theta)$ covers it (I12). F keeps the same $\mathcal X$, $P$, $N_{\text{adm}}$, $V$ and $G$ as Section 7.

### Definition

- $\Sigma$: the alphabet of symbols, of size $S$. $k:\Sigma\rightharpoonup\mathcal A$: a partial key, published **before** the claim and independently of it.
- $\Omega$: a finite and **enumerated** set of options. An option $\omega$ fixes every step: conversion, window, transposition, null, error, final reading.
- $f_\omega:\Sigma^n\to\mathcal Y\cup\{\bot\}$: the chain of steps. $\bot$ means that a condition set by the author fails (for example "three distinct digits and a length that is a multiple of 3" before the Trifid).
- A plaintext of $\mathcal Y$ may mix alphabets: at place $i$, $W_i$ has 26 letters, 27 signs (Trifid) or 10 digits.

$$F(k,\Omega):\qquad \mathcal D_F(c)=\{f_\omega(c):\omega\in\Omega\}\setminus\{\bot\},\qquad x\ \text{admissible}\iff x\in\mathcal D_F(c).$$

**Likelihood.** $\omega$ is uniform on $\Omega_x$, the options able to produce $x$, then $c$ is uniform on the ciphers that give $x$:

$$\mathcal L_F(c\mid x)=\frac1{|\Omega_x|}\sum_{\omega\in\Omega_x}\frac{\mathbf 1[f_\omega(c)=x]}{|f_\omega^{-1}(x)|}.$$

**Verified** by proof and by script on small sizes: $\sum_c\mathcal L_F(c\mid x)=1$, and $x$ is admissible if and only if $\mathcal L_F(c\mid x)>0$. The uniform distributions are reference choices, as in H3. $\mathcal X$ is limited to the plaintexts that the key can write ($\Omega_x\ne\emptyset$).

### Comparing F with models A, B and C

F observes the symbols, the other models only their pattern. We bring them back to the same observation. Assumption M says that, for a given pattern, all labellings are equivalent. For $n\le S$, with $(S)_s=S(S-1)\cdots(S-s+1)$:

$$\mathcal L_M(c\mid x)=\frac{\ell_M(\pi(c)\mid x)}{(S)_s}.$$

The factor $1/(S)_s$ does not depend on $x$. **So nothing changes for A, B and C**: $N_{\text{adm}}$, $\Pi_{\text{adm}}$, $V$ and $G$ remain those of Section 7. It acts only in the formula between models, where $\ell$ is replaced by $\mathcal L$ everywhere. $\Sigma$ is the union of the symbols of the four ciphers, counted by script.

**Exact link (verified).** Let $k_0$ be a key in which each letter has $K$ symbols, so $S=26K$. In direct reading, the average of $\mathcal L_{F(k_0\circ\sigma)}$ over all permutations $\sigma$ of $\Sigma$ is $\ell_K(\pi(c)\mid x)/(S)_s$. In other words, $A_1$ with $K$ fixed is the fixed-key model **whose key has been lost**. *Proof*: the share of the $\sigma$ that read $x$ is $\prod_a (K)_{b_a}/(S)_s$, and each occurrence brings $1/K$; this gives $\ell_K$ again.

**Nesting (verified).** If $\Omega$ contains only transpositions $\mathcal T$, then $F(k,\mathcal T)\subset C(1,\mathcal T,0,0)$.

### Common unit of freedoms

For **every** model, let $\mathcal D_M(c)$ be the set of plaintexts that the method can draw from $c$. We define

$$\Lambda_M(c)=\log_2|\mathcal D_M(c)|\ \text{(bits)},\qquad \mathbb E_{Q_{\text{unif}}}[N_{\text{adm}}]=\sum_m\frac{|\mathcal X_m|\,|\mathcal D_{M,m}(c)|}{\prod_{i\le m}|W_i|}.$$

- This is the prediction of Section 8, extended to F. For $A_1$, $\Lambda=s\log_2 26$: this is the formula of C1 again.
- **Balance**: $-\log_2\mathbb E_{Q_{\text{unif}}}[N_{\text{adm}}]$. Positive, it says that a convincing plaintext would be rare by chance; negative, that several are expected.
- The cost of a step is the rise of $\Lambda$ when it is opened. It depends on the order of opening, which will be that of the author's text.
- Two options that give the same plaintext count once.

### Precautions specific to F

1. **A small $N_{\text{adm}}$ proves nothing here.** Since the key is fixed, few plaintexts can be reached, and the only one retained may obtain $V_F=1$ if $\varepsilon_0=0$. So $N_{\text{adm}}$ or $V_F$ are never published alone. We give $\Lambda$, the balance, and $V$ between models with weights $\rho$ declared on F, on $A_1$ or $C$, and on $M_\emptyset$.
2. **$M_\emptyset$**: the cipher is unrelated to the key and to $x$, $\mathcal L_\emptyset(c\mid x)=S^{-n}$.
3. **Chance rate.** $H_F=\Pr_{Q_{\text{key}}}[\mathcal D_F(c)\cap\mathcal X\ne\emptyset]$, where $Q_{\text{key}}$ keeps the cipher and redistributes the letters of the key at random among its symbols. $H_F$ counts the chance of meeting the conditions, which $\Lambda$ ignores. It must be given: it is a real argument of the author (post-81492).
4. **Z13 and Z32 together.** The common options (key, rule from letters to digits) are fixed once only: $\Omega_{13,32}\subset\Omega_{13}\times\Omega_{32}$. We give the two separate results and the joint result.

### Adverse pass

| Objection | Reply |
|---|---|
| Ziraoui: "A model written for me alone is made to condemn me." | F applies to any reused key, and it is written before any count. $\Lambda$ is computed in the same way for the three authors. The balance may be favourable to Ziraoui: a fixed key removes the $s\log_2 26$ bits of freedom of $A_1$. |
| Ziraoui: "My key is not a choice." | Granted in the narrow setting, where only the key of Z340 is allowed. |
| Reviewer: "The list $\Omega$ decides everything." | True in part. Hence two published settings, and a conclusion only if it holds in both. |
| Reviewer: "$Q_{\text{unif}}$ is not English." | Correct. The balance is a reference; $Q_{\text{iid}}$ and $Q_{\text{perm}}$ are to be given in parallel for the parts in letters. |

## 13. Settings of the three authors (frozen by Raph on 29 December 2026, before any count)

**Authoritative file: `definitions/claims_settings.json`**, which the computing scripts must read. It has been frozen since Raph's agreement, SHA-256 `53fbaa769b9d96e68cb8ecd9d35a9c7818cc16f18bb64badd3a849d536690c68`. Any later change carries a date and a reason, and cannot rest on a result. Sources and locations: `releves/libertes-ziraoui-baber-foxon.md` (a working file in French, not included).

- **Narrow**: the published method, with its own key parameters left free, and the options that the author reports having tried.
- **Wide**: in addition, the variants of the same type for each choice of method.

### Baber and Foxon, family C

| | $h$ | $q$ | $e$ | $\mathcal T$ narrow | $\mathcal T$ wide |
|---|---|---|---|---|---|
| Baber Z13 | 0 | 0 | 0 | 2 × 7 grid, null added at the end of row 1, row 2 reversed, all column orders | null in any of the 14 cells; row 2 reversed or not |
| Baber Z32 | 1 | 0 | 0 | {id} | {id} |
| Foxon Z32 | 1 | 0 | 2 | {id, Foxon's order} | id; shifts from 0 to 16, four corners, two directions |

### Ziraoui, model F

| Step | Z13 narrow | Z13 wide |
|---|---|---|
| Key | Z340 | Z340 or Z408 |
| Letter → digit | units digit of the rank | also: reversed rank, sum of the digits (variants cited by Foxon, p. 4) |
| Signs of the zodiac | ⑧ = 4; ⟂ = 1 or 6 | also: ⟂ read as the ⊥ of the key |
| Differences | none, or absolute | also: differences modulo 10, in both directions |
| Trifid | six assignments, successive groups | also: reading by columns |
| Final reading | as it is, last letter ignored, two published errors | any one letter ignored or changed |

| Step | Z32 narrow | Z32 wide |
|---|---|---|
| Key and digits | as for Z13 | as for Z13 |
| Symbols outside the key | nulls | nulls or digits of the zodiac, as Ziraoui does for Z13 |
| Triangles | no change, or ▲ read as ◬ | each triangle may be read as another |
| Window of coordinates | 10 digits in a row, nulls skipped, any start, two directions, two orders | 6, 8 or 10 digits; nulls skipped or not |
| Condition | latitude 44 ± 3, longitude 60 ± 3 (post-81505) | the whole map |
| Remaining letters | free anagram | free anagram |

**The rule "nulls skipped" comes from Ziraoui's text.** It reports finding two sequences of coordinates in the zone, plus one in reverse. Our script finds exactly two sequences forwards and one in reverse when the nulls are skipped.

### Ambiguous texts: variants to be tested

| Claim | Ambiguity | Variants |
|---|---|---|
| Ziraoui Z13 | final R: filler or error | both are in the narrow setting |
| Ziraoui Z13 | "three symbols" before the Trifid | exactly three (retained) or at most three |
| Ziraoui Z32 | first version by a 4 × 5 grid, later replaced | free anagram (retained), and grid alone in parallel |
| Ziraoui Z32 | convincing place | school within 800 m (post-4803), or any place in the zone |
| Baber Z13 | role of the keywords | all orders (retained), and only those of a declared list of words |
| Baber Z13 | format of the name | first name + surname, then the four formats of chapter 10 |
| Baber Z32 | RADIAN or RADIANS | both, with 32 letters |
| Foxon Z32 | coordinates or place name | coordinates (narrow), place names added (wide) |
| All, Z13 | circles 5, 7 and 9 (reservation of I1) | three readings; F is defined only for the reading retained |

### Lists of plaintexts to be closed before the count

These lists do not exist yet. Each must come from a named source and be deposited, with its SHA-256, before the first computation.

1. **Names and aliases of suspects**, for Ziraoui: a list published before January 2021 by a source other than Ziraoui.
2. **Dictionary and language model**, for the phrases. A plaintext counts as being as convincing as the author's if $P(x)\ge P(x^*)$ under this model.
3. **Numbers and wordings** "radians and inches", common to Baber and Foxon.
4. **Schools and places on the map**, for the coordinates and the place names. The geomagnetic model and its year are missing from Ziraoui's text.

Two solutions of the same cipher are compared on the **union** of their lists (Section 9).

**Coverage check (script).** The published path of each author is an option of that author's narrow setting. `python3 code/check_fixed_key.py` verifies it and writes `definitions/check_fixed_key.json`. It counts nothing on the real ciphers.

### Entries of the register, entered on 29 December 2026

| # | Statement | Status |
|---|---|---|
| D9 | Model F: fixed key and enumerated options, for any claim that reuses a key | Definition (a convention) |
| D10 | In direct reading, the pattern model with $K$ symbols per letter is the average of the fixed-key model over all labellings of the symbols | Verified (proof and script) |
| D11 | $\mathbb E_{Q_{\text{unif}}}[N_{\text{adm}}]$ can be computed for every model from $\Lambda_M$; for $A_1$, $\Lambda=s\log_2 26$ | Verified (proof and script) |
| I4 | Z340: 63 symbols, recounted on the published key | Verified (arXiv 2403.17350, fig. 44; `data/z340_key.csv`) |
| I13 | The key of Z340 applied by Ziraoui agrees with the published key, on all the symbols that Ziraoui reads | Verified by script, under the identification of the G of Z32 with the sign shaped like a 6 in Figure 44 |
