# 🗣️ Étude : dire les notes dans d'autres langues

*État des lieux, décembre 2026. Aucune modification de l'application : ce document décrit ce qu'il faudrait savoir et décider avant, éventuellement, de faire reconnaître d'autres noms de notes que do, ré, mi.*

**Principe retenu** : la langue des noms de notes suit la langue de l'interface. Un Français qui veut apprendre à lire en C D E choisit l'anglais (ou l'allemand) ; un anglophone qui veut dire do ré mi choisit le français.

---

## 1. En bref

| Langue | Noms des notes | Modèle Vosk léger | Difficulté estimée |
|---|---|---|---|
| Français | do ré mi fa sol la si | `small-fr-0.22` (utilisé aujourd'hui) | référence |
| Espagnol | do re mi fa sol la si | `small-es-0.42` | 🟢 facile |
| Italien | do re mi fa sol la si | `small-it-0.22` | 🟢 facile |
| Catalan | do re mi fa sol la si | `small-ca-0.4` | 🟢 facile |
| Roumain | do re mi fa sol la si | **aucun** | 🟢 facile (avec le modèle français) |
| Portugais (Brésil) | dó ré mi fá sol lá si | `small-pt-0.3` | 🟡 moyen |
| Allemand | C D E F G A **H** | `small-de-0.15` | 🟠 moyen à difficile |
| Polonais | C D E F G A **H** (et do ré mi pour chanter) | `small-pl-0.22` | 🟠 moyen à difficile, non mesuré |
| Néerlandais | C D E F G A **B** | `small-nl-0.22` | 🔴 difficile, non mesuré |
| Anglais | C D E F G A B | `small-en-us-0.15` | 🔴 difficile |

**Ce qu'il faut retenir :**

- **Les langues en do ré mi ne posent presque aucun problème.** Les syllabes sont les mêmes qu'en français. Le **modèle français actuel**, avec la même grammaire de 7 mots, reconnaît à peu près aussi bien l'espagnol, le catalan, le roumain et l'italien que le français. Le portugais du Brésil est en retrait, car son « ré » se prononce « hé ».
- **Les langues en lettres changent la nature des erreurs, et c'est le vrai problème.** En do ré mi, un mot mal entendu est presque toujours *non compris* : l'app fait « hein ? » et le joueur répète, sans pénalité. En lettres, le mot mal entendu devient *une autre note*, donc **une erreur comptée** alors que le joueur avait juste. En anglais, c'est arrivé à 1 mot sur 5 dans le test.
- **Les confusions en lettres sont connues et inévitables avec un petit modèle.** En anglais : D ↔ B et G ↔ E. En allemand : H ↔ A, et C, D ↔ G. Elles viennent du son lui-même (des lettres qui riment), pas d'un réglage. Restreindre la grammaire aux notes du niveau ne les corrige pas.
- **Le premier niveau du parcours (Mi Sol) devient E G en anglais**, c'est-à-dire l'une des paires les plus confondues du test. Le parcours devrait être réordonné par langue.
- Un seuil de confiance peut transformer une partie des fausses erreurs en « hein ? ». Il en retire environ la moitié, au prix d'environ 16 % de bonnes réponses ignorées (voir § 5.4).

---

## 2. Comment chaque langue nomme les notes

### Syllabes fixes (« do fixe ») : es, it, pt, ro, ca

En France, en Italie et en Espagne, les syllabes se sont attachées à des hauteurs fixes : do = C, ré = D, mi = E, fa = F, sol = G, la = A, si = B. Dans les langues romanes, do, ré, mi, fa, sol, la et si nomment les notes comme les lettres C à B en anglais. Les mots sont donc les mêmes. Seule la prononciation change, et quelques détails comptent pour la reconnaissance :

| Langue | Différences avec le français |
|---|---|
| Espagnol, italien, roumain | « re » au *r* roulé ou battu, voyelles nettes ; « do » court |
| Catalan | « do » avec un *o* ouvert ; « la » peut se réduire (« lə ») |
| Portugais du Brésil | « ré » se dit **« hé »** (*r* initial aspiré) ; « dó », « fá », « lá » sont accentués à l'écrit |

### Lettres « à l'anglaise » : en, nl

Surtout dans les régions anglophones et dans certaines régions néerlandophones, les notes sont désignées par les sept premières lettres de l'alphabet latin. Le néerlandais écrit les mêmes lettres que l'anglais, B compris pour le si, mais les prononce à sa façon. Les altérations, elles, suivent l'allemand : fis, bes… Prononcés à la néerlandaise, C, D, E, G et B finissent tous par le même son « é ».

En anglais, il existe aussi un solfège, mais il est **mobile** (do = la tonique, pas le C) et il utilise « ti » : dans les pays anglophones, « si » a été remplacé par « ti » par Sarah Glover au XIXe siècle, pour que chaque syllabe commence par une lettre différente. Un anglophone qui lit des notes dit donc C D E, pas do ré mi.

### Lettres « à l'allemande » : de, pl

L'Allemagne, la Scandinavie et les pays slaves ont un autre système : leur gamme de do majeur est C D E F G A H. **B** désigne le si bémol, et **H** le si. En Pologne, l'enseignement utilise les deux systèmes : aux lettres correspondent les noms C – Do, D – Re, E – Mi, F – Fa, G – Sol, A – La, H – Si. Les lettres servent à la théorie, les syllabes au chant.

### Comment les lettres se prononcent (c'est là que tout se joue)

| | C | D | E | F | G | A | si |
|---|---|---|---|---|---|---|---|
| Anglais | « si » | « di » | « i » | « èf » | « dji » | « éï » | B « bi » |
| Allemand | « tsé » | « dé » | « é » | « èf » | « gué » | « a » | H « ha » |
| Néerlandais | « sé » | « dé » | « é » | « èf » | « rhé » | « â » | B « bé » |
| Polonais | « tsè » | « dè » | « è » | « èf » | « guiè » | « a » | H « ha » |

Les syllabes françaises ont 7 voyelles et 7 consonnes presque toutes différentes. Avec les lettres, au contraire, **4 à 5 noms sur 7 se terminent par la même voyelle**. Ils ne diffèrent que par une consonne très brève au début du mot. C'est un problème bien connu en reconnaissance vocale ([Fanty et Cole, 1990](https://www.isca-archive.org/icslp_1990/fanty90_icslp.html)) : l'« E-set » est un sous-ensemble très difficile de neuf lettres : B, C, D, E, G, P, T, V, Z. Cinq de nos sept notes anglaises en font partie.

---

## 3. Les modèles de reconnaissance disponibles

L'app utilise Vosk dans le navigateur, avec un petit modèle d'environ 40 Mo et une grammaire limitée aux noms de notes. La page officielle des modèles précise que la plupart des petits modèles permettent de reconfigurer le vocabulaire à la volée, ce qui est indispensable pour la grammaire de 7 mots.

| Langue | Petit modèle | Taille | Taux d'erreur publié | Licence |
|---|---|---|---|---|
| Français | `vosk-model-small-fr-0.22` | 41 Mo | 23,95 % (CV) | Apache 2.0 |
| Anglais | `vosk-model-small-en-us-0.15` | 40 Mo | 9,85 % (LibriSpeech) | Apache 2.0 |
| Allemand | `vosk-model-small-de-0.15` | 45 Mo | 13,75 % (Tuda) | Apache 2.0 |
| Espagnol | `vosk-model-small-es-0.42` | 39 Mo | 16,02 % (CV) | Apache 2.0 |
| Italien | `vosk-model-small-it-0.22` | 48 Mo | 16,88 % (CV) | Apache 2.0 |
| Portugais | `vosk-model-small-pt-0.3` | 31 Mo | 32,60 % (CV) | Apache 2.0 |
| Néerlandais | `vosk-model-small-nl-0.22` | 39 Mo | 22,45 % (CV) | Apache 2.0 |
| Polonais | `vosk-model-small-pl-0.22` | 50 Mo | 18,36 % (CV) | Apache 2.0 |
| Catalan | `vosk-model-small-ca-0.4` | 42 Mo | non publié | Apache 2.0 |
| Roumain | — | — | — | — |

Source : la [liste officielle des modèles Vosk](https://alphacephei.com/vosk/models), qui ne liste aucun modèle roumain. Le taux d'erreur publié porte sur de la parole libre, pas sur 7 mots. Il ne sert qu'à comparer grossièrement les modèles entre eux. Un utilisateur [juge le modèle polonais](https://github.com/alphacep/vosk-api/issues/1644) tout simplement fantastique, bien meilleur que Whisper tiny/small et beaucoup plus rapide.

**Vérification du vocabulaire** (les mots de la grammaire doivent exister dans le modèle) :

- les 7 lettres existent dans les modèles anglais et allemand ;
- do re mi fa sol la si existent dans les modèles espagnol, italien et catalan ;
- le modèle portugais n'a pas « fa », seulement « **fá** » : la grammaire devra utiliser les formes accentuées.

---

## 4. Ce que dit l'expérience des autres : Lichess

Lichess (échecs en ligne) propose de jouer à la voix avec exactement la même technologie : Vosk dans le navigateur, avec un modèle anglais de 40 Mo. Les coups se disent en lettres (e4, d5…), ce qui le rend directement comparable. Les constats publics des développeurs et des joueurs :

- il est très difficile pour un petit modèle de 40 Mo de distinguer les colonnes de l'échiquier pour tous les accents et dans tous les environnements ;
- des joueurs signalent que le système confond parfois « a » et « e » ;
- la solution conseillée est l'alphabet phonétique : jouer marche mieux avec l'alphabet OTAN, comme « queen echo 4 » ou « pawn delta 4 ».

L'alphabet phonétique n'a pas d'équivalent naturel pour les notes : personne ne dit « Charlie Delta Echo » en lisant une partition. Cette piste n'est pas transposable.

---

## 5. Mesure : un test avec des voix de synthèse

Pour aller au-delà de la littérature, j'ai fait un test reproductible dans un bac à sable. Les scripts sont dans le dossier `etude/`.

### 5.1 Protocole

- **Voix** : synthèse espeak-ng dans chaque langue, avec 8 timbres (4 masculins, 4 féminins) et 2 débits (150 et 220 mots par minute).
- **Énoncés** : des suites de 6 notes au hasard. Chaque nom est dit seul, suivi d'une pause de 0,15 à 0,45 s, comme on lit dans l'app (« si… sol… fa… »).
- **Conditions** : en calme, et avec un bruit blanc assez fort (rapport signal sur bruit de 15 dB).
- **Volume** : 192 suites, soit 1 152 notes, par condition.
- **Reconnaissance** : Vosk avec une grammaire limitée aux 7 noms plus « inconnu », envoyée par tranches de 0,25 s comme un micro. Pour le français, ce sont exactement les mots et variantes de l'app (« scie », « six », « ray »…).
- **Mesure** : chaque suite reconnue est alignée sur la suite dite. On compte :
  - les **bonnes notes** ;
  - les **substitutions** : une autre note reconnue, donc une erreur pour le joueur ;
  - les **omissions** : rien de reconnu, donc un « hein ? » sans pénalité.

**Modèles testés** : français 0.22, anglais 0.15, allemand 0.15 et catalan 0.4, qui sont les versions courantes. Pour l'espagnol, l'italien et le portugais, seules les **anciennes versions** (es-0.3, it-0.4, pt-0.3) étaient accessibles depuis le bac à sable. Les modèles néerlandais et polonais n'étaient pas accessibles, et il n'existe pas de modèle roumain.

> ⚠️ **Limites importantes.** Les voix de synthèse sont plus pauvres et plus régulières que de vraies voix, et il n'y a ni accent ni hésitation réels. Le français, qui marche « très très bien » en vrai, n'obtient ici que 89 % en calme : **les chiffres absolus sous-estiment la réalité**. Il faut lire les écarts entre langues et les *types* d'erreurs, pas les pourcentages bruts.

### 5.2 Résultats

| Voix → modèle | Modèle | Juste (calme) | Juste (bruit) | Substitutions (erreur comptée) | Omissions (« hein ? ») |
|---|---|---|---|---|---|
| **fr → fr** (référence) | fr-0.22 | **89,4 %** | 57,6 % | **0,3 %** | 26,1 % |
| es → fr | fr-0.22 | 82,3 % | 62,5 % | 6,7 % | 20,9 % |
| it → fr | fr-0.22 | 78,5 % | 56,4 % | 1,0 % | 31,6 % |
| ca → fr | fr-0.22 | 83,2 % | 61,1 % | 4,8 % | 23,1 % |
| ro → fr | fr-0.22 | 82,3 % | 64,1 % | 2,7 % | 24,1 % |
| pt (Brésil) → fr | fr-0.22 | 68,1 % | 50,0 % | 12,7 % | 28,3 % |
| ca → ca | ca-0.4 | **94,3 %** | 76,0 % | 8,9 % | 5,9 % |
| es → es | es-0.3 (ancien) | 50,2 % | 50,2 % | 0,1 % | 49,7 % |
| it → it | it-0.4 (ancien) | 44,8 % | 54,7 % | 0,1 % | 50,2 % |
| pt → pt | pt-0.3 | 40,8 % | 54,0 % | 0,8 % | 51,8 % |
| **en → en** (C D E…) | en-us-0.15 | 74,0 % | 82,1 % | **21,5 %** | 0,4 % |
| en → en (do re mi… ti) | en-us-0.15 | **98,6 %** | 85,4 % | 0,0 % | 8,0 % |
| **de → de** (C D E… H) | de-0.15 | 82,3 % | 76,4 % | **18,3 %** | 2,3 % |
| nl → de (faute de modèle nl) | de-0.15 | 50,3 % | 41,3 % | 52,1 % | 2,1 % |
| pl → de (faute de modèle pl) | de-0.15 | 47,4 % | 35,6 % | 40,2 % | 18,3 % |
| de → fr (contrôle) | fr-0.22 | 49,8 % | 40,1 % | 26,0 % | 29,1 % |

Les substitutions et les omissions sont comptées sur l'ensemble des deux conditions, calme et bruit.

### 5.3 Ce que montrent les chiffres

**1. Le modèle français suffit pour les langues en do ré mi.** En calme, l'espagnol, le catalan et le roumain atteignent 82-83 %, contre 89 % pour le français. Les rares erreurs comptées viennent surtout de « do », souvent entendu « fa », ou pas entendu du tout. Le portugais du Brésil est en retrait (68 %) : son « ré » prononcé « hé » et son « dó » ouvert sont loin du français.

**2. Un modèle natif récent fait mieux.** Le modèle catalan, testé dans sa version actuelle, est le meilleur résultat du test en do ré mi (94 %). Les mauvais scores de l'espagnol, de l'italien et du portugais avec leur propre modèle viennent très probablement des anciennes versions testées, qui perdent presque tous les « do », « re » et « fa ». Les versions actuelles (es-0.42, it-0.22) annoncent un taux d'erreur nettement plus bas, **mais elles n'ont pas été testées**.

**3. En lettres, les erreurs changent de nature.** En français, 0,3 % de substitutions : quand le modèle doute, il ne reconnaît rien. En anglais (21,5 %) et en allemand (18,3 %), il reconnaît **une autre note**. Les confusions principales du test :

| Langue | Note dite → note reconnue | Fréquence |
|---|---|---|
| Anglais | **D → B** | 104 fois (D juste seulement 28 % du temps) |
| Anglais | **G → E** | 74 fois (G juste 40 % du temps) |
| Anglais | G → D, D → E | 23 et 18 fois |
| Allemand | **H → A** | 80 fois (H juste 42 % du temps) |
| Allemand | D → G, C → G | 34 et 18 fois |

Toutes ces paires riment : « di/bi », « dji/i », « ha/a », « dé/gué ».

**4. Le solfège anglais (do re mi fa so la ti) est excellent** : 98,6 % en calme, aucune substitution. Mais ce n'est pas ainsi qu'un anglophone nomme les notes qu'il lit (c'est du do mobile, voir § 2). Selon le principe retenu, un anglophone qui veut dire do ré mi choisit simplement le français.

**5. Un modèle d'une langue voisine ne remplace pas le bon modèle pour les lettres.** Le néerlandais et le polonais passés dans le modèle allemand tombent sous 51 %, avec énormément de substitutions. Il faudra leurs propres modèles, qui existent.

### 5.4 Deux remèdes testés

**Grammaire limitée aux notes du niveau.** Avec seulement E et G au lieu des 7 lettres, l'anglais passe de 57 % à 72 % de bonnes réponses sur cette paire, mais la moitié des erreurs restent. Pour D et B (54 %), H et A (75 %) et D et G (80 %), il n'y a aucun gain net. La confusion est acoustique : réduire le choix ne l'enlève pas.

**Seuil de confiance.** Vosk donne une confiance pour chaque mot. Un mot sous le seuil serait traité comme « pas compris » (un « hein ? ») plutôt que comme une erreur :

| Seuil | Anglais : bonnes réponses gardées | Anglais : fausses erreurs restantes | Allemand : bonnes gardées | Allemand : fausses erreurs restantes |
|---|---|---|---|---|
| aucun | 100 % | 100 % | 100 % | 100 % |
| 0,6 | 93 % | 78 % | 94 % | 73 % |
| 0,8 | 84 % | 48 % | 82 % | 55 % |
| 0,9 | 78 % | 30 % | 73 % | 43 % |

Le seuil divise environ par deux les fausses erreurs, mais un joueur qui a bien répondu entend alors « hein ? » une fois sur six. C'est un compromis à régler, pas une solution. Avec le modèle français et sa grammaire à variantes, la confiance est inutilisable : presque tous les mots justes ont une confiance basse, il ne faudrait donc pas l'activer en do ré mi.

---

## 6. Conséquences sur l'ergonomie du site

### Pour toutes les nouvelles langues de voix

- **Un modèle par langue** (31 à 50 Mo) à télécharger une seule fois, uniquement pour la langue choisie. Vosk garde le modèle en cache dans le navigateur ; avec des fichiers nommés par langue (`model.fr.tar.gz`…), plusieurs modèles devraient pouvoir cohabiter sans changer le *service worker*, mais c'est à vérifier, tout comme le repère « modèle déjà téléchargé » qu'il faudrait tenir par langue. Si l'on change de langue, le nouveau modèle se télécharge, et il faut revenir en ligne une fois.
- **Une table de variantes par langue** (l'équivalent de « scie », « six », « ray » en français), à construire avec de vraies voix, et à vérifier contre le vocabulaire du modèle (« fá » et non « fa » en portugais).
- **La voix chantée (hauteur) ne dépend d'aucune langue** : elle marche déjà partout.
- **L'avis « Dis le nom des notes en français »** ajouté à la traduction disparaîtrait pour les langues reconnues.

### Langues en do ré mi (es, it, ca, ro, pt)

- **Changement minimal** : l'interface affiche déjà do ré mi. Seules la grammaire et, éventuellement, le modèle changent.
- Deux options :
  1. **garder le modèle français** pour tous, avec quelques variantes en plus (« re », « dó », « hé » pour le portugais) : aucun téléchargement en plus ;
  2. **un modèle natif** par langue : meilleur en théorie (catalan à 94 %), mais il faut tester les versions récentes.
- **Roumain** : faute de modèle, le modèle français est la seule option, et il s'en sort bien (82 % en calme).

### Langues en lettres (en, de, nl, pl)

Ici, ce n'est plus seulement la voix qui change, c'est **tout ce qui affiche un nom de note** :

- les touches du clavier (C D E… au lieu de Do Ré Mi), en ligne comme en étoile ;
- la règle des tierces : la chaîne « do mi sol si ré fa la do » devient « C E G B D F A C », ou H en allemand et en polonais ;
- les noms de notes dans les conseils, les fiches de niveau (« Mi3 · Sol3 »), les bilans, l'historique et la révision ;
- le palais mental des interlignes, entièrement bâti sur des jeux de mots français (*raie* ≈ ré, *fagot* ≈ fa) : il n'a plus de sens en lettres et serait à réinventer ou à retirer ;
- le mode Deux mains : la grammaire de 49 paires devient « C G », « A A »…, qui sont plus confusables ;
- **l'ordre du parcours** : le premier niveau Mi Sol devient E G, l'une des pires paires en anglais. Il faudrait commencer par des paires bien distinctes (C et F en anglais ; A et F en allemand), et regrouper les notes qui riment plus tard dans le parcours ;
- **la règle de pénalité** : avec 20 % de fausses erreurs, les seuils actuels (98 % pour réussir, 100 % pour l'étoile) deviennent presque inaccessibles en anglais et en allemand, même pour un lecteur parfait. Il faudrait au minimum un seuil de confiance (§ 5.4), et peut-être des objectifs différents par langue.

---

## 7. Évaluation de la difficulté

| Langue | Difficulté | Pourquoi | Ce qu'il faudrait faire |
|---|---|---|---|
| Espagnol, italien, catalan | 🟢 Facile | Mêmes syllabes ; modèle français déjà correct, modèle natif possible | Grammaire + variantes ; tester les modèles récents avec de vraies voix |
| Roumain | 🟢 Facile | Mêmes syllabes ; le modèle français fonctionne | Modèle français + variantes |
| Portugais (Brésil) | 🟡 Moyen | « ré » dit « hé », « dó » ouvert ; modèle natif ancien | Variantes « hé » ; tester le modèle natif |
| Allemand | 🟠 Moyen à difficile | Lettres ; H ↔ A, C/D ↔ G ; 18 % de fausses erreurs | Affichage en lettres, parcours réordonné, seuil de confiance |
| Polonais | 🟠 Moyen à difficile (non mesuré) | Lettres comme l'allemand (H ↔ A probable) ; bon modèle réputé | Idem allemand ; mesurer avec le modèle polonais |
| Néerlandais | 🔴 Difficile (non mesuré) | Lettres ; C, D, E, G, B finissent toutes en « é » | Idem ; mesurer avec le modèle néerlandais |
| Anglais | 🔴 Difficile | Lettres de l'« E-set » ; D ↔ B, G ↔ E ; 21 % de fausses erreurs | Idem, et le premier niveau (E G) à revoir en priorité |

---

## 8. Si l'on voulait aller plus loin (sans toucher à l'app actuelle)

1. **Enregistrer de vraies voix.** Quelques locuteurs natifs par langue lisent une centaine de notes au hasard, par exemple avec une page de test séparée qui enregistre, sans rien évaluer. Les scripts d'`etude/` accepteraient ces enregistrements à la place de la synthèse.
2. **Tester les modèles récents** : espagnol 0.42, italien 0.22, néerlandais 0.22 et polonais 0.22.
3. **Commencer par une langue en do ré mi**, par exemple l'espagnol ou l'italien : c'est presque uniquement une grammaire, sans toucher à l'affichage.
4. **Ne s'attaquer aux lettres qu'ensuite**, et en commençant par l'allemand (moins de confusions que l'anglais), avec un parcours réordonné et un seuil de confiance.

---

## Annexe : reproduire le test

Le dossier `etude/` contient :

- `tts.py` : synthèse espeak-ng (paquet Python `espeakng-loader`) ;
- `experience.py` : les conditions, la génération des suites, la reconnaissance et l'alignement ;
- `restreint.py` : la grammaire limitée aux notes du niveau ;
- `confiance.py` : le seuil de confiance ;
- `resultats/` : un fichier JSON par condition, avec la matrice de confusion complète.

Il faut `pip install vosk espeakng-loader numpy scipy` et les modèles décompressés dans `/tmp/m/` (chemin modifiable en tête d'`experience.py`). Puis :

```bash
cd etude
python3 experience.py fr en de "es>fr"
```

---

## Sources

- [Liste des modèles Vosk](https://alphacephei.com/vosk/models) (tailles, taux d'erreur, licences)
- [Solfège](https://en.wikipedia.org/wiki/Solf%C3%A8ge), [Musical note](https://en.wikipedia.org/wiki/Musical_note) et [Letter notation](https://en.wikipedia.org/wiki/Letter_notation), Wikipédia (en)
- [Music Theory / Music Notation Systems](https://en.wikibooks.org/wiki/Music_Theory/Music_Notation_Systems), Wikibooks
- [Solmization](https://www.britannica.com/art/solmization), Encyclopædia Britannica
- [Gama C-dur](https://zpe.gov.pl/a/D10LpzlIG), ressource pédagogique du ministère polonais de l'Éducation (zpe.gov.pl)
- Fanty et Cole, [Speaker-independent English alphabet recognition: experiments with the E-set](https://www.isca-archive.org/icslp_1990/fanty90_icslp.html), ICSLP 1990
- Lichess : [Voice Recognition Beta](https://lichess.org/@/Lichess/blog/lichess-voice-recognition-beta/TQaZJVbb), [How to Lichess Voice](https://cy.lichess.org/ublog/nWrypoWI/redirect) et discussions du forum
- [vosk-api, ticket 1644](https://github.com/alphacep/vosk-api/issues/1644) (avis sur le modèle polonais)
