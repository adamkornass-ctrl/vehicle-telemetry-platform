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
