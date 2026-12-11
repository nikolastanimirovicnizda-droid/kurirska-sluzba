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
