# Verify-Before-Done — profiel en controllercontract

**Scope:** GitHub-profielbewijs. Beheer van Webactueel-skills, Drive-bronnen en triplet-/manifest-hashes blijft bij `webactueel-workflow` en zijn bestaande validators; dit profielproject is **geen tweede controller**.

## Herhaalbare opleveringscheck

1. **Preflight:** bepaal exact doel, branch, bron, toestemming en `NO_TOUCH`-grenzen. De enige eigenaar van de wijziging voert uit.
2. **Kleinste wijziging:** gebruik een branch/PR. Geen automatische merge, publicatie, repo-herconfiguratie, emails of wijzigingen bij klanten.
3. **Read-after-write:** herlees exact het geschreven bestand via GitHub; bij merge ook de openbare profielpagina. Bevestig commit/head en geslaagde CI.
4. **Bewijs versus claim:** onderscheid `PASS`, `FAIL`, `BLOCKED` en `NOT_RUN`. Een HTTP 200 bewijst alleen bereikbaarheid; een browseremulatie bewijst geen echte smartphone; CI bewijst geen productie-effect. Claim geen niet-gemeten snelheid-, conversie- of omzetstijging.
5. **Controllergrens:** gebruik voor Skill-/Drive-/repo-triplet, manifests, hashes en bronpariteit uitsluitend de canonieke `webactueel-workflow`-bron en bestaande validatiestap. Geen verzonnen `validate_triplet.py`, tweede manifest of kopie van Drive-waarheid in dit profielproject.
6. **Afronding:** rapporteer open punten en de volgende kleinste actie. `NOT_RUN` is nooit `PASS`; sla geen bewijsloze 10/10 op.

## Automatische controles

- Bestaand: `.github/workflows/profile-readme-ci.yml` met `.github/scripts/profile_audit.py` controleert verplichte koppen en gewenste pinvolgorde uit `Yolol100/.github/github-admin.json`.
- Nieuw: `.github/workflows/profile-health.yml` voert op PR syntaxis/unit-tests uit en op `main`-wijzigingen, wekelijkse planning en handmatige start de live gezondheidscontroles. Het controleert HTTPS-linkbereikbaarheid, lokale ankers, openbare bio en 390/1440 px browserweergave (inclusief de zes gepinde repositories).
- Aanvaard geen verbreding van het domein-toestemmingsbereik zonder review van `.github/profile-health.json`. Redirects buiten de toegestane hosts worden geweigerd. Alle checks zijn read-only.
- Bij ontbrekende data, browser, rechten, netwerk of canonieke pinconfig: `FAIL` of `NOT_RUN` met aantoonbare reden. Rapporten staan in GitHub Actions-job-samenvattingen; geen klantdata in logs.

## Handmatige eindcontrole

Echte smartphonebediening en hoe een recruiter het profiel begrijpt, blijven menselijke controles. Ook de inhoudelijke juistheid van claims en de individuele bewijslinks heeft een periodieke review nodig.
