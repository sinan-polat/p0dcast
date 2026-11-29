# DIP Grafik-generator

Generator til Det Islamiske Perspektivs faste grafik: intro, gæste-intro, navneskilt,
kapitel, citat, følg, overgang og outro. Teksten kan rettes – stil, marginer, animation
og lyd er låst til grafikpakken. Eksporterer MP4 i 4K eller 1080p (16:9 og 9:16) med lyd.

Alt kører i browseren. Klip og billeder bliver på computeren og uploades ingen steder.
Eksport kræver Chrome eller Edge på en computer.

## Læg den online med GitHub Pages (ca. 5 min.)

1. Log ind på github.com → **New repository** → navn fx `dip-grafik` → **Public** → **Create repository**.
2. Klik **uploading an existing file** og træk filerne `index.html` og `.nojekyll` ind → **Commit changes**.
3. Gå til **Settings → Pages**. Under *Build and deployment* vælg **Deploy from a branch**,
   branch **main** og mappe **/ (root)** → **Save**.
4. Efter 1–2 minutter ligger generatoren på `https://<dit-brugernavn>.github.io/dip-grafik/`.

Vil I bruge jeres eget domæne (fx `grafik.dipodcast.dk`), skrives det under **Settings → Pages → Custom domain**.

## Opdatering

Erstat `index.html` med en ny version (Add file → Upload files) – siden opdateres af sig selv.

## Nyt i 1.15: Nyt navneskilt, præcise DIP-farver

- Navneskiltet: samme animation, mindre skrift, let gennemsigtig boks, der passer til teksten.
  Ingen "Det Islamiske Perspektiv" under navnet – i stedet personens stilling, hvis man skriver en
  (Reel → *Stilling under navnet*, huskes pr. person).
- Alle grafikker bruger de præcise DIP-farver: Mørk #191818 · Grøn #61CB97 · Rød #BD4040 · Hvid #FFFFFF.

## Nyt i 1.14: Nyt Reel-panel, ingen hak

- **Episode** og **Hvem er reelen med?** er menuer øverst. *＋ Ny episode …* og *＋ Tilføj navn …* gemmer
  nye i menuen til næste gang.
- Sektionerne folder ud én ad gangen og viser en kort status, når de er lukkede.
- Tider skrives som min:sek, og **Nu** henter tiden fra preview. Stil og placering vælges med knapper,
  til/fra med kontakter.
- Ingen hak, mens man skriver: lyden i preview mixes kun om, når noget der ændrer lyden er ændret – og
  i små bidder. Før faldt preview til ca. 13 billeder/sek. under skrivning med lyd tændt, nu holder den 60.

## Nyt i 1.12: Ord-effekter, episode-mærkat

**Reel → 6 · Ord-effekter**: ord eller tal, der popper op på et bestemt tidspunkt i klippet.
- *Stort ord* – et eller få ord på en grøn blok, der slår ind (fx FRIHED).
- *Markering* – en sætning, hvor en grøn overstregning fejer ind bag ordene linje for linje.
- *Tal/fakta* – et stort grønt tal, der tæller op, med en kort forklaring under.

Placering *Øverst* (under episode-mærkatet), *Midt* (over brystet) eller *Nederst* – og skyderne
*Op/ned* og *Størrelse* finjusterer hver effekt; preview hopper hen til effekten, mens du trækker.
Navneskiltet kan sættes til et bestemt tidspunkt i klippet (tomt = automatisk lige efter overgangen). Står navneskilt eller
citat i midten samtidig, flyttes ordet op – et tal-kort venter i stedet til bagefter. Lille pop-lyd kan slås fra.

Episoden vises nu tre steder: "SENESTE EPISODE · EP. #24" i hooket, "EP. #24 | #ForsvarTørklædet" øverst
gennem klippet, og "Se hele episode #24" på slutkortet. Ingen swoosh på første billede længere.

## Nyt i 1.10: Citater i reelen

Under **Reel → 5 · Citater på skærmen**: tryk **+ Tilføj citat**, skriv tidspunktet i klippet (fx `1:42`)
og hvad der siges. Citatet kommer frem netop der i reelen – også når pauser er klippet ud – med navnet fra
navneskiltet under. `*stjerner*` gør ordene grønne. *Brug tiden i preview* tager tidspunktet fra preview,
og siden flytter selv et citat, der ville ligge oven i navneskiltet eller et andet citat. Citaterne kommer
med både i browser-eksporten og i FFmpeg-pakken.

## Nyt i 1.9: Hurtig eksport med FFmpeg

Under **Reel → 5 · Hurtig eksport** laver siden en lille renderpakke i stedet for selve videoen.
FFmpeg på computeren klipper, beskærer og koder så den lange optagelse med grafikkortets encoder
(NVIDIA, Intel eller AMD på Windows, Apple på Mac) – mange gange hurtigere end i browseren.

1. Tryk **Hurtig eksport med FFmpeg** og vælg **mappen hvor klippet ligger**.
2. Åbn den nye mappe `DIP_Reel_..._render` og dobbeltklik på **Lav_video.bat**.
3. Første gang tilbyder den at installere FFmpeg (gratis, via winget). Den finder selv klippet,
   vælger den hurtigste encoder, og åbner mappen med den færdige video bagefter.

Resultatet er billede for billede det samme som browser-eksporten (samme hook, klip, zoom, grafik og lyd).

Mac: åbn Terminal, skriv `bash ` og træk `lav_video.command` ind, tryk Enter.

Også i 1.9: billedet i browser-eksporten kom ca. 45 ms for sent i forhold til lyden ved klip med
B-frames (det meste fra CapCut og telefoner). Det er rettet.

## Nyt i 1.7: Reel

Fanen **Reel** laver en færdig 9:16-reel i 4K (2160×3840) og 60 billeder/sek. ud fra ét klip:

1. **Vælg klippet** (vandret eller lodret, gerne flere hundrede MB – intet uploades).
2. **Billedudsnit**: træk i billedet for at flytte det, scroll eller brug skyderen for at skalere.
   *Fyld skærmen* / *Vis hele billedet*. Er billedet mindre end skærmen, fyldes resten med en sløret version.
3. **Hook**: siden finder selv de mest intense 4–8 sekunder (mellem to pauser) og lægger dem først med
   mærkat, overskrift og swoosh. *Andet forslag* skifter til næste kandidat, eller skriv tiderne selv.
   Sæt `*stjerner*` om de ord i overskriften, der skal være grønne.
4. **Redigering**: lange pauser klippes ud, og hvert andet klip får et punch-in zoom, så klippene ikke ses.
   Navneskilt efter overgangen og slutkort med *Se hele episoden*.

Derefter **Eksportér**. Tidslinjen viser forløbet: hook → overgang → klippet → slutkort.

## Nyt i 1.6

- **Thumbnails**: YouTube (1920×1080, under 2 MB) og to kvadratiske covers (3000×3000) i samme stil som
  de tidligere episoder. Vælg skabelonen *Thumbnail*. Træk og scroll i felterne for at placere talerne.
- **Gem direkte i en mappe**: sæt flueben ved *Gem direkte i en mappe*, så skrives store filer direkte til
  disken under eksporten i stedet for at ligge i hukommelsen (kun på siden selv, ikke inde i Claude).
- **Projektfiler**: *Gem projekt* gemmer al tekst og alle indstillinger som en lille .json-fil. *Åbn projekt*
  henter det hele igen; siden fortæller hvilke klip og billeder der skal vælges igen.
- **Episodepakke**: én knap laver gæste-intro, intro, outro, navneskilt til hver taler, overgang, følg-skilt
  og thumbnails i både 16:9 og 9:16, sorteret i mapperne Fuld-skaerm, Overlays og Thumbnails.

## Automatiske tests (GitHub Actions)

Hver gang `index.html` pushes, kører fanen **Actions → Test generatoren** af sig selv. Den
- åbner siden i Chrome og tjekker for fejl,
- tegner alle skabeloner og sammenligner med referencebillederne i `tests/golden/`,
- eksporterer navneskilt som MP4 og gennemsigtig MOV, thumbnails og en samlet test-episode og tjekker filerne med ffprobe.

Et grønt flueben betyder at alt virker. Ved rødt kan billederne der afviger hentes under *testresultater*.
Er designet ændret med vilje, laves nye referencebilleder lokalt med `python tests/run_tests.py --update`.

## Byg en episodepakke på GitHub

**Actions → Byg episodepakke → Run workflow**: skriv episode nr., titel, undertitel og talernes navne og
vælg 4K eller 1080p. Efter nogle minutter ligger zip-filen under *Artifacts* på kørslen.
Fotos af talerne lægges i mappen `pakke/` som `taler1.jpg`, `taler2.jpg`, `taler3.jpg`.
