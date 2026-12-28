;;; Museum site objects: the retronet address, the resolver at 10.99.0.2 and the LPD printer at 10.99.0.50.
(with-open-file (i "FEP7:>standalone-objects.text.8")
  (with-open-file (o "FEP7:>standalone-objects.text" :direction :output)
    (loop for l = (read-line i nil nil) while l do
      (write-line (if (search "ADDRESS INTERNET" l) "ADDRESS INTERNET 10.99.0.219" l) o)
      (when (search "SECURE-SUBNETS" l)
        (write-line "ROOT-DOMAIN-SERVER-ADDRESS INTERNET 10.99.0.2" o)
        (write-line "QUERY-ROOT-DOMAIN-SERVERS-RECURSIVELY YES" o)
        (write-line "DEFAULT-PRINTER HPM477" o)
        (write-line "DEFAULT-BITMAP-PRINTER HPM477" o)))
    (dolist (l '("" "HOST GATEWAY" "SITE STANDALONE" "SYSTEM-TYPE UNIX" "ADDRESS INTERNET 10.99.0.2" "SERVICE DOMAIN UDP DOMAIN-SIMPLE"
                 "" "HOST PRINTSERVER" "SITE STANDALONE" "SYSTEM-TYPE UNIX" "ADDRESS INTERNET 10.99.0.50"
                 "SERVICE HARDCOPY TCP UNIX-LPD" "SERVICE PRINTER-QUEUE-CONTROL TCP UNIX-LPD"
                 "SPOOLED-PRINTER HPM477 LPD-PRINTER-NAME hpm477"
                 "" "PRINTER HPM477" "TYPE LASERWRITER-2" "SITE STANDALONE" "PRETTY-NAME \"Museum LaserJet\"" "HOST PRINTSERVER"))
      (write-line l o))))
(with-open-file (o "FEP7:>Hello.boot" :direction :output)
  (dolist (l '("Hello I333" "Hello Local" "Set Boot Options :Site Name Standalone"
               "Set Boot Options :Namespace Descriptor File FEP7:>standalone-namespace.text"))
    (write-line l o)))
(with-open-file (o "FEP7:>Local.boot" :direction :output)
  (write-line "Set Network Address CHAOS|1200,INTERNET|10.99.0.219;mask=255.255.255.0" o))
;;; The world carries timestamp 8 of this namespace.  A changes file that does not reach back that far makes
;;; Genera reload the whole objects file at boot.
(with-open-file (o "FEP7:>standalone-namespace-changes.text" :direction :output) (format o "TIMESTAMP 21~%"))
(let ((log (with-open-file (i "FEP7:>standalone-namespace-log.text.8") (loop for l = (read-line i nil nil) while l collect l))))
  (with-open-file (o "FEP7:>standalone-namespace-log.text.21" :direction :output)
    (dolist (l log) (write-line l o)) (write-line "11/03/26 02:00:00 HOST XL1200 by LISPM.  Old timestamp was 20." o)))
