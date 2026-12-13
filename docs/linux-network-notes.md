dlaczego ss pokazał docker-proxy, a nie nginx? 
sudo ss -tlnp | grep 8080
Nie jest no nginx, ponieważ port 8080 po stronie hosta(komputera) trzyma proces dockera, który przekazuje ruch do kontenera.Sam nginx jest w odizolowanej sieci kontenera.
docker run -d --name web -p 8080:80 nginx
Wniosek do notatki: bez -p kontener jest osiągalny po swoim adresie z Ubuntu, ale nie z Windowsa ani z przeglądarki, i dlatego potrzebujemy -p
-p 8080:80. Prawie dobrze. Lewa liczba (8080) to port na Twoim komputerze (hoście), na którym nasłuchuje Docker (proces docker-proxy, który widziałeś w ss) i skąd przekazuje ruch dalej. Prawa liczba (80) to port wewnątrz kontenera, na którym nasłuchuje nginx. Zamiast "nasłuchujący od kontenera" napisz "nasłuchujący w kontenerze".

DNS. Tak: tłumaczy nazwy (np. github.com) na adresy IP. U Ciebie pytania o nazwy przechodzą przez serwer 192.168.128.1, a on dopytuje dalej.

Adres IP i port. Adres IP: identyfikuje interfejs sieciowy, więc jedno urządzenie może mieć kilka adresów (jak Twoje Ubuntu: 127.0.0.1, 192.168.129.39, 172.17.0.1). 
Port natomiast nie jest przestrzenią między dwoma urządzeniami. 
To liczba (0–65535) wskazująca, która usługa lub proces na jednym urządzeniu ma odebrać ruch. 
Połączenie to dopiero para: adres IP i port po jednej stronie oraz adres IP i port po drugiej.

Dobra analogia do notatki: adres IP to adres budynku, a port to numer mieszkania w tym budynku.
 Listonosz (sieć) dostarcza list pod adres, ale dopiero numer mieszkania mówi, do którego lokatora (procesu) trafi, np. 80 to "mieszkanie" serwera WWW,
 a 22 to SSH
SSH nasłuchuje na porcie 22, jesli przy probie polaczenia damy parametr -p z innym portem dostaniemy informacje, ze polaczenie jest odrzucone.

FastAPI a uvicorn. To dwie osobne rzeczy, które współpracują, i najłatwiej to zrozumieć na analogii z restauracją.

FastAPI to kuchnia. Zawiera logikę aplikacji: wie, że żądanie GET /health ma wywołać funkcję health(), sprawdza poprawność danych, generuje dokumentację /docs. Sam jednak nie umie odbierać połączeń z sieci, jest tylko biblioteką Pythona.
uvicorn to kelner przy drzwiach. Nasłuchuje na porcie (u Ciebie 8000), przyjmuje połączenia HTTP od przeglądarki lub curl, zamienia surowy tekst żądania na obiekt Pythona i przekazuje go FastAPI. Potem odbiera odpowiedź i odsyła ją klientowi. To serwer aplikacji.

Rozmawiają przez wspólny standard o nazwie ASGI, dlatego uvicorn może uruchomić też inne frameworki. W poleceniu uvicorn app.main:app pierwsza część to ścieżka do modułu (plik app/main.py), a po dwukropku nazwa zmiennej w tym pliku (app = FastAPI(...)). Opcja --reload każe uvicornowi obserwować pliki i restartować aplikację po zapisie, więc używamy jej tylko w czasie pracy.

Znasz już podobny układ: nginx też "przyjmował połączenia", a w prawdziwych wdrożeniach często stoi przed uvicornem jako reverse proxy (pamiętasz tydzień 1?). Wdrożenie wygląda wtedy tak: klient, potem nginx, potem uvicorn, potem FastAPI.

--host 0.0.0.0: tu trzeba poprawić. To nie znaczy "brak połączenia z hostem" ani "host nie ma adresu IP". Opcja --host mówi serwerowi, na którym adresie ma nasłuchiwać. Pamiętasz wynik ip -br a? Twoje Ubuntu ma kilka adresów: 127.0.0.1 (pętla zwrotna), 192.168.129.39 (eth0) i 172.17.0.1 (docker0). Wartości mają różne skutki:

127.0.0.1 (domyślna w uvicornie): serwer jest dostępny tylko z tego samego komputera. Inne maszyny i kontenery go nie zobaczą.
0.0.0.0: to "wszystkie interfejsy naraz". Serwer odpowiada, niezależnie od tego, którym adresem ktoś do niego przyjdzie.

Komunikat z dnia 1 (Bind for 0.0.0.0:8080 failed: port is already allocated) znaczył więc, że Docker chciał zająć port 8080 na wszystkich adresach komputera, ale ktoś już go trzymał. Ma to duże znaczenie w kontenerach: aplikacja z 127.0.0.1 w środku kontenera byłaby niedostępna przez -p, bo ruch przychodzi na jego eth0. W tygodniu 5 użyjemy właśnie 0.0.0.0. Wadą jest to, że serwer jest widoczny w każdej sieci, w której jest komputer, więc w produkcji kontroluje się to zaporą i reverse proxy.
Pierwszy błąd (okno B).

bash
curl -i http://127.0.0.1:8000/health
curl -i http://127.0.0.1:8000/healthy
Pierwsza komenda zwróci HTTP/1.1 404 Not Found i {"detail":"Not Found"}, a druga 200 OK. Serwer działa, odpowiada i rozmawia po HTTP, ale nie zna ścieżki /health, bo ją przemianowałeś.
Drugi błąd. W oknie A naciśnij Ctrl+C, żeby zatrzymać serwer. Potem w oknie B:
bash
curl -i http://127.0.0.1:8000/health
Tym razem dostaniesz curl: (7) Failed to connect ... Connection refused. Nie ma tu żadnego kodu HTTP ani treści odpowiedzi, bo nikt nie odpowiedział.

Kiedy jest włączony uvicorn i ma dopisane dane, to po reloadzie serwera dane sa wymazane.
 Nawet niewinne dopisanie komentarzu i zapisanie pliku powoduje reload i usunięcie danych.
 Powodem jest brak pamieci na zapisanie danych długotrwałych, bazy danych np.
Obserwacja jest dokładnie trafna: zapis pliku powoduje przeładowanie, a po nim dane znikają. Poprawić trzeba tylko przyczynę, bo „brak pamięci“ to nie to.

Co jest nie tak z przyczyną. Komputer ma pamięci pod dostatkiem, a problem leży w tym, gdzie aplikacja trzyma dane. Słownik latest jest zwykłą zmienną Pythona, czyli żyje w pamięci operacyjnej (RAM) procesu. Gdy proces się kończy, system zwalnia jego pamięć, a razem z nią cały słownik. --reload robi dokładnie to: zabija stary proces uvicorna i uruchamia nowy, czysty. Nikt nie zapisał danych w żadnym miejscu, które przeżyje koniec procesu, więc to decyzja projektowa (na razie świadoma), a nie brak miejsca.

Połączenie z dniem 1. To ten sam mechanizm, który zadziałał przy pliku w kontenerze:

	Co jest tymczasowe	Co znika
Słownik w aplikacji	pamięć procesu	po restarcie procesu
Plik w kontenerze	warstwa zapisu kontenera	po docker rm

W obu przypadkach dane, które mają przetrwać, trzeba zapisać poza tym, co jest tymczasowe: w bazie danych albo w pliku na wolumenie. Wniosek na przyszłość: --reload jest tylko na czas pracy, ale w produkcji dane też znikają przy każdym wdrożeniu nowej wersji, awarii czy przeniesieniu aplikacji na inną maszynę (w Kubernetesie to codzienność). Dlatego aplikacje projektuje się tak, żeby same nie trzymały ważnych danych, a przekazywały je do bazy. Wrócimy do tego przy wolumenach w Dockerze i w Kubernetesie.

Gdybyś zapisywał słownik do pliku JSON przy każdym POST, dane przeżyłyby reload serwera, ale nie przeżyłyby usunięcia kontenera, chyba że plik leży na wolumenie.
#####################Testy Loctus
Przed i po
100 użytkowników	z sleep (0,3 s)	bez sleep
POST: mediana	301 ms	1 ms
POST: 95. percentyl	320 ms	19 ms
GET: mediana / 95. percentyl	1 / 6 ms	1 / 3 ms
Żądań na sekundę (łącznie)	66	80,5
Błędy	0	0