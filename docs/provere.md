1. Prijava
   korisnicko_ime: kurir / lozinka: kurir123 -> Uspešna prijava, poruka: "Dobro došli, Jovan!"
   korisnicko_ime: dispecer / lozinka: dispecer123 -> Uspešna prijava, poruka: "Dobro došli, Marko!"
   korisnicko_ime: kurir / lozinka: pogresna lozinka -> Neuspešna prijava, poruka: "Pogrešno korisničko ime ili lozinka."
   korisnicko_ime: prazno / lozinka: prazno -> Neuspešna prijava, poruka: "Pogrešno korisničko ime ili lozinka."
   korisnicko_ime: nepostojeće (marko) / lozinka: pogresna lozinka -> Neuspešna prijava, poruka: "Pogrešno korisničko ime ili lozinka."

2. Moje pošiljke
   klijent / aleksandar11 -> klik na "Moje pošiljke", prikazuje se tabela, poruka: "Još nemate pošiljki."
   kurir / kurir123 -> link "Moje pošiljke" se ne prikazuje u navigaciji
   dispecer / dispecer123 -> link "Moje pošiljke" se ne prikazuje u navigaciji
   kurir / kurir123 -> ručno otvorena adresa /moje-posiljke -> vraća na prijavu, poruka: "Ova stranica je dostupna samo prijavljenim klijentima."
   neprijavljen korisnik -> ručno otvorena adresa /moje-posiljke -> vraća na prijavu, ista poruka

3. Nova pošiljka
   Ekspres, Novi Sad, jedan paket 3,5 kg -> pošiljka kreirana, cena 850 din (700 + 150 doplata za Vojvodinu)
   Standard, Beograd, dva paketa po 1 kg -> pošiljka kreirana, cena 350 din
   Ekspres, [Beograd], dva paketa po 15 kg (ukupno tačno 30 kg) -> pošiljka kreirana, cena [1000] din (gornja granica)
   Standard, [Beograd], dva paketa po 15 kg (ukupno tačno 30 kg) -> pošiljka kreirana, cena [700] din (gornja granica)
   Ukupno 30,01 kg -> odbijeno, poruka: "Ukupna težina 30.01 kg nije u cenovniku (najviše 30 kg po pošiljci).", u bazi nije nastao novi zapis
   Svi paketi prazni -> odbijeno, poruka: "Pošiljka mora imati bar jedan paket.", u bazi nije nastao novi zapis
   Paket sa težinom 0 -> odbijeno, poruka: "Paket 1: težina i dimenzije moraju biti veće od nule.", u bazi nije nastao novi zapis
   Paket sa težinom, bez dimenzija -> odbijeno, poruka: "Paket 1: unesite težinu i sve tri dimenzije.", u bazi nije nastao novi zapis
   Prazno ime (bez required u HTML-u) -> odbijeno, poruka: "Ime primaoca je obavezno polje.", ostala polja ostaju popunjena
   Otkupnina 1500 -> pošiljka kreirana, u tabeli otkupnina red sa iznosom 1500, datumi naplate i isplate prazni
   Otkupnina prazna -> pošiljka kreirana, u tabeli otkupnina nema reda za tu pošiljku
   Svaka uspešna pošiljka -> u istorija_statusa jedan red sa statusom "Kreirana", u racun jedan red sa iznosom
   Paketi jedne pošiljke -> sifra_paketa kreće od 1 za svaku pošiljku (npr. pošiljka 2 ima pakete 1 i 2)

4. Detalji pošiljke
   klijent, klik na šifru pošiljke -> prikazani primalac, dostava, paketi, istorija statusa, račun i otkupnina
   klijent, ručno otvorena adresa /posiljka/999 -> 404 Not Found (pošiljka ne postoji)
   kurir, ručno otvorena adresa /posiljka/1 -> vraća na prijavu, poruka: "Ova stranica je dostupna samo prijavljenim klijentima."

5. Brisanje pošiljke
   klijent, detalji neodobrene pošiljke -> Obriši -> Odustani -> vraća na detalje, pošiljka nije obrisana
   klijent, detalji neodobrene pošiljke sa otkupninom -> Obriši -> Da, obriši -> prvi pokušaj: greška "tried to blank-out primary key column 'otkupnina.sifra_posiljke'", u bazi se ništa nije obrisalo
   ispravka: dodat cascade="all, delete-orphan" na veze pošiljke sa paketima, istorijom, računom i otkupninom
   ponovljena provera -> poruka "Pošiljka br. X je obrisana.", obrisani su i paketi, istorija, račun, otkupnina i primalac
   odobrena pošiljka (datum_odobrenja ručno upisan) -> dugme Obriši se ne prikazuje
   odobrena pošiljka, ručno otvorena adresa /posiljka/X/obrisi -> vraća na detalje, poruka: "Pošiljka je već odobrena i ne može se obrisati.", pošiljka ostaje u bazi

6. Dispečer: sve pošiljke
   dispecer, klik na "Sve pošiljke" -> prikazane pošiljke svih klijenata sa trenutnim statusom
   filter "Kreirana" -> prikazane samo pošiljke u statusu Kreirana
   filter "Isporučena" -> poruka: "Nema pošiljki za izabrani filter."
   ručno otvorena adresa /dispecer/posiljke?status=abc -> prikazane sve pošiljke, bez greške
   klijent, ručno otvorena adresa /dispecer/posiljke -> vraća na prijavu, poruka: "Ova stranica je dostupna samo dispečerima."

7. Odobravanje pošiljke
   dispecer, klik na "Odobri" -> poruka "Pošiljka br. X je odobrena.", status Odobrena, dugme nestaje; u bazi popunjeni sifra_dispecera i datum_odobrenja, nov red u istorija_statusa
   klijent, detalji odobrene pošiljke -> status Odobrena, dva reda u istoriji, dugme Obriši se ne prikazuje
   ista pošiljka otvorena u dve kartice, odobrena u prvoj pa klik na Odobri u drugoj -> poruka "Pošiljka br. X nije u statusu Kreirana i ne može se odobriti.", u istoriji samo jedan red Odobrena
   filter "Odobrena" -> prikazane samo odobrene pošiljke
   prvi pokušaj odobravanja -> greška "The CSRF token is invalid"; uzrok: [upiši šta je bilo]; posle ispravke odobravanje radi

8. Dodela kuriru
   dispecer, odobrena pošiljka, izabran kurir, klik na Dodeli -> poruka "Pošiljka br. X je dodeljena kuriru Jovan Marković.", status Dodeljena kuriru; u bazi nov red u dodela i u istorija_statusa
   posle dodele lista kurira prikazuje trenutno opterećenje (npr. 56.00/100.00 kg)
   kurir ima 56 kg, pošiljka br. 8 od 30 kg, limit 85.90 kg (56 + 30 - 0.1) -> odbijeno, poruka: "Kurir Jovan Marković ne može da preuzme pošiljku od 30.00 kg: danas već ima 56.00 kg, a limit je 85.90 kg."; u bazi nema nove dodele, status ostaje Odobrena
   kurir ima 56 kg, pošiljka br. 8 od 30 kg, limit tačno 86.00 kg -> dodela uspela (gornja granica, 56 + 30 = 86)
   pošiljka u statusu Kreirana -> nema forme za dodelu, samo dugme Odobri
   prvi pokušaj dodele -> greška "The CSRF token is invalid"; ispravljeno skriveno polje csrf_token (zaboravljene zagrade) u formi za dodelu; posle ispravke dodela radi

9. Kurir: promena statusa
   kurir, pošiljka br. 7: Dodeljena kuriru -> Preuzeta -> U dostavi -> Isporučena, svaki put ponuđen samo dozvoljen sledeći status; posle isporuke pošiljka nestaje sa liste kurira
   klijent, detalji pošiljke br. 7 -> trenutni status Isporučena, istorija ima 6 redova: Kreirana, Odobrena, Dodeljena kuriru, Preuzeta, U dostavi, Isporučena
   U dostavi -> Neuspešna dostava bez napomene -> prvi pokušaj: status promenjen iako napomena nije upisana
   uzrok: provera napomene je izostala, a poruka o napomeni je stajala uz proveru prelaza
   ispravka: razdvojene dve provere (dozvoljen prelaz, pa obavezna napomena)
   ponovljena provera -> odbijeno, poruka: "Za neuspešnu dostavu morate upisati razlog u napomenu.", status se ne menja
   U dostavi -> Neuspešna dostava sa napomenom "Primalac nije kod kuće" -> status promenjen, napomena vidljiva u istoriji kod klijenta, zatim ponuđen samo status U dostavi
   pošiljka u statusu Preuzeta, izmenjen HTML (value opcije = Isporučena) -> odbijeno, poruka: "Prelaz iz statusa „Preuzeta” u „Isporučena” nije dozvoljen.", status se ne menja
   klijent, ručno otvorena adresa /kurir/posiljke -> vraća na prijavu, poruka: "Ova stranica je dostupna samo kuririma."

10. Kurir: neuspešne dostave i otkupnina
    pošiljka u dostavi, prva neuspešna dostava sa napomenom -> u listi kurira "(neuspešno: 1/3)", pošiljka ostaje kod kurira
    druga neuspešna dostava -> "(neuspešno: 2/3)", pošiljka ostaje kod kurira
    treća neuspešna dostava -> poruka: "Pošiljka br. X: 3. neuspešna dostava, pošiljka se vraća pošiljaocu.", pošiljka nestaje sa liste kurira
    klijent, detalji te pošiljke -> trenutni status Vraćena pošiljaocu, u istoriji tri neuspešne dostave sa napomenama i poslednji red: "Automatski posle 3 neuspešna pokušaja dostave."
    pošiljka sa otkupninom pre isporuke -> u detaljima: "Još nije naplaćena."
    pošiljka sa otkupninom označena kao Isporučena -> status Isporučena, u detaljima prikazan datum naplate, u tabeli otkupnina popunjen datum_naplate, datum_isplate prazan
    pošiljka bez otkupnine označena kao Isporučena -> isporuka uspela bez greške
    istorija u detaljima sortirana po šifri zapisa umesto po vremenu -> Neuspešna dostava i Vraćena pošiljaocu upisani u istoj sekundi prikazuju se ispravnim redom

11. Plaćanje računa
    klijent, neodobrena pošiljka -> u detaljima nema dugmeta, poruka: "Račun možete platiti posle odobrenja pošiljke."
    klijent, odobrena neplaćena pošiljka -> klik na "Plati račun" -> poruka "Račun od X din je plaćen.", prikazan datum uplate; u tabeli racun popunjen datum_uplate; u listi Moje pošiljke piše Plaćeno
    ista pošiljka otvorena u dve kartice, plaćena u prvoj pa klik na "Plati račun" u drugoj -> poruka: "Račun za ovu pošiljku je već plaćen.", datum uplate se ne menja
    izmenjen HTML (action forme na neodobrenu pošiljku br. 3) -> poruka: "Račun možete platiti tek kada dispečer odobri pošiljku.", datum_uplate za pošiljku 3 ostaje prazan.
12. Isplata otkupnine
    dispecer, klik na "Otkupnine" -> prikazana samo naplaćena otkupnina pošiljke br. 1 (10.000 din) sa dugmetom "Isplati klijentu"; nenaplaćena otkupnina pošiljke br. 2 se ne prikazuje
    klik na "Isplati klijentu" za pošiljku br. 1 -> prvi pokušaj: poruka "Otkupnina za pošiljku br. 1 je već isplaćena.", a u bazi datum_isplate ostao prazan
    uzrok: okrenut uslov u proveri ponovne isplate (is None umesto is not None)
    ispravka: uslov promenjen u "elif otkupnina.datum_isplate is not None"
    ponovljena provera -> poruka "Otkupnina od 10000.00 din isplaćena klijentu Aleksandar Tošić.", u tabeli otkupnina popunjen datum_isplate, kod klijenta u detaljima "Isplaćena vama: [18.12.2026. 13:30]"
    lista otkupnina otvorena u dve kartice, isplata u prvoj pa klik u drugoj -> poruka: "Otkupnina za pošiljku br. 1 je već isplaćena.", datum isplate se ne menja
    izmenjen HTML (action forme na pošiljku br. 2, otkupnina nije naplaćena) -> poruka: "Otkupnina za pošiljku br. 2 još nije naplaćena od primaoca.", datum_isplate ostaje prazan
    izmenjen HTML (action forme na pošiljku bez otkupnine) -> 404 Not Found

13. Otkazivanje pošiljke
    dispecer, pošiljka A (Kreirana), Otkaži bez razloga -> odbijeno, poruka: "Za otkazivanje morate upisati razlog.", status se ne menja
    dispecer, pošiljka A (Kreirana), Otkaži sa razlogom -> poruka "Pošiljka br. 1 je otkazana.", status Otkazana, razlog vidljiv u istoriji kod klijenta
    izmenjen HTML (action forme za otkazivanje na pošiljku br. 3, status Preuzeta) -> odbijeno, poruka: "Pošiljka br. 3 je u statusu „Preuzeta” i ne može se otkazati.", status ostaje Preuzeta
    pošiljka br. 4 dodeljena kuriru danas (1 kg) -> opterećenje kurira 1.00/100.00 kg; posle otkazivanja pošiljke br. 4 -> opterećenje 0.00/100.00 kg, pošiljka nestaje sa liste kurira
    pošiljka br. 2 (Dodeljena kuriru) otkazana -> nestaje sa liste kurira
    filter "Otkazana" -> prikazane otkazane pošiljke, bez dugmadi za akcije
    klijent, detalji otkazane pošiljke -> dugme Obriši se ne prikazuje
    klijent, ručno otvorena adresa /posiljka/1/obrisi za otkazanu pošiljku -> poruka: "Pošiljka se može obrisati samo dok je u statusu Kreirana.", pošiljka ostaje u bazi
    napomena: opterećenje kurira računa samo dodele napravljene danas (dnevni limit); pošiljka dodeljena prethodnog dana ne ulazi u današnje opterećenje

14. Više korisnika: pristup samo svojim podacima
    (u primer-podaci dodati klijent marija/marija123 i kurir petar/petar123, limit 50 kg)
    marija, "Moje pošiljke" -> poruka "Još nemate pošiljki.", pošiljka klijenta Aleksandra se ne prikazuje
    marija, ručno otvorena adresa /posiljka/1 (pošiljka klijenta Aleksandra) -> 404 Not Found
    marija, ručno otvorena adresa /posiljka/1/obrisi -> 404 Not Found, pošiljka ostaje u bazi
    petar, "Moje dostave" -> poruka "Trenutno nemate dodeljenih pošiljki.", pošiljka dodeljena Jovanu se ne prikazuje
    dispecer, dodela pošiljke klijentke Marije -> u padajućoj listi oba kurira (Jovan x/100.00 kg, Petar 0.00/50.00 kg); dodeljena Petru
    petar, "Moje dostave" -> prikazana Marijina pošiljka; kurir (Jovan) -> prikazana samo Aleksandrova pošiljka

15. Zastarela forma (CSRF)
    dve kartice: u prvoj prijavljen klijent, u drugoj prijava kao dispečer; u prvoj, bez osvežavanja, klik na "Odjava" -> zahtev odbijen zbog neispravnog CSRF tokena; umesto stranice "400 Bad Request" vraća na početnu, poruka: "Stranica je zastarela (npr. posle prijave u drugoj kartici). Osvežite stranicu i pokušajte ponovo."
    klik na link (GET) u istoj situaciji -> CSRF se ne proverava kod GET zahteva; ruta proverava ulogu i vraća na prijavu jer je u sesiji sada drugi korisnik

16. Zaboravljena lozinka (simulacija)
    klik na "Zaboravili ste lozinku?" na stranici za prijavu -> otvara se forma za zahtev podršci
    popunjeno korisničko ime i kontakt -> vraća na prijavu, poruka: "Zahtev je prosleđen podršci. Kontaktiraćemo vas radi postavljanja nove lozinke."
    nepostojeće korisničko ime -> ista poruka (ne otkriva se da li nalog postoji)
    prazan kontakt (bez required u HTML-u) -> greška: "Kontakt (email ili telefon) je obavezno polje.", korisničko ime ostaje upisano
    napomena: zahtev se nigde ne čuva i ne šalje; funkcionalnost je simulacija
