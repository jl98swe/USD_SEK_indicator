# USD/SEK från 2021

En högre kurs betyder att en dollar kostar fler kronor. Öppna [indikatorn](https://jl98swe.github.io/USD_SEK_indicator/) efter publicering eller öppna `docs/index.html` lokalt. Sidan innehåller diagram, en jämförelse av faktorer och alla utvärderade vändpunkter. Använd som underlag för bevakning. Signalerna har många falsklarm.

## Kom igång

Python 3.11 eller senare räcker. Inga paket eller API-nycklar behövs. Kör från projektroten.

```powershell
py -m unittest -v
py build.py
py update.py
py -m unittest -v
py build.py
```

De två första kommandona använder medföljande historik. De tre sista hämtar och testar aktuell data och bygger om sidan. Använd `python3` i Linux. Filerna i docs skapas på nytt vid varje körning. Redigera template.html för att ändra webbsidan.

## Publicera ett nytt repo från zip-filen

Packa upp och öppna PowerShell i mappen med publish.ps1. Git och GitHub CLI måste vara installerade. Logga in med `gh auth login` som jl98swe med rättighet att skriva arbetsflöden. Kör vid behov `gh auth setup-git`. Kör sedan `./publish.ps1`. Skriptet skapar det publika repot jl98swe/USD_SEK_indicator, skickar en första commit, aktiverar Pages via Actions och startar uppdateringen. Det skriver inte över befintlig historik. Om repot redan har skapats separat, kopiera i stället filerna till dess klon, inklusive .github, och välj GitHub Actions under Settings → Pages.

Arbetsflödet körs på push till main, manuellt och vardagar 22.37 UTC. Det behöver skrivrättighet till main för att spara data. Kontrollera fliken Actions efter första körningen. Misslyckas Pages vid första push innan aktivering kan körningen startas om när Pages är aktivt. Schemakörningar kan stängas av efter lång inaktivitet på GitHub.

## Regler

| Horisont | Tidigare trend | Senaste fönster | Varning före vändning | Mål efter vändning |
|---|---|---|---|---|
| Kort | 2 % på 4 veckor | 1 vecka | 1–3 veckor | 2 % inom 4 veckor |
| Medel | 4 % på 13 veckor | 3 veckor | 1–6 veckor | 4 % inom 13 veckor |
| Lång | 6 % på 26 veckor | 6 veckor | 1–12 veckor | 6 % inom 39 veckor |

Tidigare trend mäts före det senaste fönstret. Efter en uppgång bevakas nedgång, efter en nedgång bevakas uppgång. Varning kräver att USA:s tvåårsränta rör sig i bevakad riktning och att antingen det breda dollarindexet eller EUR/SEK gör detsamma. Kursbekräftelse testar USD/SEK och tvåårsräntan separat. Bevakning visas när bara räntevillkoret uppfylls. Ingen varning säger inget säkert om fortsatt trend. Indikatorn använder inte rättade framtida extrempunkter för att skapa signaler.

USD/SEK = EUR/SEK dividerat med EUR/USD. Kronans förändring mot euron är en jämförelse som också påverkas av euron. Den är inte ett oberoende mått på svenska makrochocker. Det breda dollarindexet innehåller flera valutor. Fördjupningen jämför även korta och långa ränteskillnader samt nominella handelsviktade index. Dessa ingår inte i huvudregeln. Historisk konsensus för inflationsöverraskningar, ränteterminer och fullständiga realtidsversioner av makrodata ingår inte.

## Testets avgränsning

- Veckans sista gemensamma handelsdag används. Signalen dateras till följande fredag för att ta hänsyn till Fed H.10. Veckor utan gemensam notering stoppar bygget. Under helgveckor kan utfallet avse torsdag. Bedömningsdatum för senaste signalen begränsas till dagens datum.
- Facit är högsta eller lägsta veckokurs i ett symmetriskt fönster med varningstidens längd på varje sida. Det krävs även tillräcklig rörelse från en tidigare kurs och en efterföljande motrörelse enligt tabellen. Vid lika värden används första extrempunkten. Modellen kan fånga lokala rekyler.
- Första signalen i en riktning startar en spärr lika lång som varningsfönstret. Motsatt signal bryter spärren. Matchning sker i tidsordning mot första ännu omatchade extrempunkt i rätt riktning. Start och slut begränsas till utvärderingsbara fönster. Fönster nära testets kanter kan ha ofullständig matchning.
- Riktning och snitt avser kursförändring från signalveckan till 4, 13 eller 39 veckor senare med tecken vänt för nedgångssignaler. Inga kostnader, räntor eller positioner ingår. Fler signaler kan ha känd slutkurs än fullständigt facit för vändpunkter.
- Fasta regler testas kronologiskt. Testet av prefix kontrollerar att senare observationer inte ändrar tidigare signaler när ingångsdata är oförändrade. Inga vikter skattas. Reglerna valdes med kännedom om historiken. Få överlappande utfall och reviderade källor begränsar slutsatserna. Historiken i CSV räknas om och tidigare versioner finns i Git.
- docs/historik.csv visar veckovillkoren före spärr. docs/latest.json visar det senaste underlaget. Flaggornas ordning står i model.RULES. Status är en aktuell bedömning, vilket inte måste vara ett nytt larm.

## Datakällor

[Federal Reserve via FRED](https://fred.stlouisfed.org/) med DEXSDUS, DEXUSEU, DTWEXBGS, DGS2, DGS10 och GS10. [OECD via FRED](https://fred.stlouisfed.org/series/IR3TIB01SEM156N) med IR3TIB01SEM156N, IR3TIB01USM156N och IRLTLT01SEM156N. [BIS via FRED](https://fred.stlouisfed.org/series/NBSEBIS) med NBSEBIS och NBUSBIS. [Sveriges riksbank](https://www.riksbank.se/sv/statistik/rantor-och-valutakurser/) via SWEA med SEGVB2YC och SEGVB10YC. Svenska dagsräntor läggs till vid första lyckade API-anropet. Amerikanska och svenska tvåårsräntor jämförs på gemensamma dagar.

Fed publicerar valutorna veckovis. Daglig hämtning innebär därmed inte dagliga nya signaler. Huvudserier äldre än 16 dagar stoppar uppdateringen. För kompletterande källor behålls tidigare data vid fel och varning visas. Månadsserier används efter 75 dagar från månadens första dag. Respektive leverantörs villkor gäller för data.
