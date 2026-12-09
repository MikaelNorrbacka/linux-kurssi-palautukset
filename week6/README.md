# HOW EVERYTHING WORKS AND INFO

SearXNG runs inside a Docker container and Container status and resource usage are shown in the `docker ps` and `docker stats` screenshots in this folder.

Nginx (Reverse Proxy) forwards requests from `http://195.148.31.207/salainenhakukone` to the local SearXNG container (`127.0.0.1:8080`), making the search engine accessible directly via the web URL.
Virtual Hosts are separated server blocks and document roots for the different domains and pages:
  - `http://srv052.dyn.oulu.net/
  - `http://fip-195-148-31-207.kaj.poutavm.fi/`
  - `srv052.dyn.oulu.net` and `fip-195-148-31-207.kaj.poutavm.fi` are configured with their own `server` blocks and document roots, each DNS name serves its own distinct web page.
