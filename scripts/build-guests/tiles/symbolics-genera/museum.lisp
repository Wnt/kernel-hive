;;; -*- Mode: LISP; Syntax: Common-Lisp; Package: CL-USER; Base: 10 -*-
;;; Museum additions, loaded from the init file.
;;; Genera asks the resolver for records of class ANY.  The museum's resolver, like most later ones, answers
;;; class INTERNET only.
(scl:advise neti:domain-query :before museum-internet-class nil
  (when (eq (or (third scl:arglist) :*) :*)
    (setq scl:arglist (list* (first scl:arglist) (or (second scl:arglist) :*) :internet
                             (or (nthcdr 3 scl:arglist) (list t))))))

;;; A small text browser on top of the CL-HTTP client that is part of this world.  CL-HTTP's own SHOW-URL prints
;;; the HTML source; Show Web Page lays the text out in the Listener and makes every link a presentation that
;;; the mouse can click, which is how the rest of Genera works.

(defvar *web-page-home* "http://www.yahoo.com/")
(defvar *web-page-history* nil "Addresses shown before the current one, newest first.")
(defvar *web-page-current* nil)

(dw:define-presentation-type web-address ()
  :no-deftype t
  :description "a web address"
  :parser ((stream) (values (dw:accept '((string)) :stream stream :prompt nil)))
  :printer ((object stream) (write-string object stream)))

(defun web-url-join (base ref)
  "The absolute address for REF found on the page BASE, or NIL when it is not a web page."
  (let* ((ref (string-trim '(#\space #\tab #\return) ref))
         (ref (subseq ref 0 (position #\# ref)))
         (colon (position #\: ref))
         (slash (position #\/ ref))
         (host-start (+ 7 (or (search "http://" base :test #'char-equal) 0)))
         (host-end (or (position #\/ base :start (min host-start (length base))) (length base))))
    (cond ((zerop (length ref)) nil)
          ((and (> (length ref) 7) (string-equal "http://" ref :end2 7)) ref)
          ((and colon (or (null slash) (< colon slash))) nil)
          ((and (> (length ref) 1) (string= "//" ref :end2 2)) (string-append "http:" ref))
          ((char= (char ref 0) #\/) (string-append (subseq base 0 host-end) ref))
          (t (let* ((query (or (position #\? base) (length base)))
                    (dir (position #\/ base :end query :from-end t))
                    (root (if (and dir (>= dir host-end)) (subseq base 0 (1+ dir))
                              (string-append (subseq base 0 host-end) "/"))))
               (loop while (and (>= (length ref) 2) (string= "./" ref :end2 2)) do (setq ref (subseq ref 2)))
               (loop while (and (>= (length ref) 3) (string= "../" ref :end2 3))
                     do (setq ref (subseq ref 3))
                        (let ((up (position #\/ root :end (1- (length root)) :from-end t)))
                          (when (and up (>= up host-end)) (setq root (subseq root 0 (1+ up))))))
               (string-append root ref))))))

(defvar *web-entities*
        '(("amp" . "&") ("lt" . "<") ("gt" . ">") ("quot" . "\"") ("nbsp" . " ") ("copy" . "(c)") ("reg" . "(R)")
          ("trade" . "(TM)") ("middot" . "-") ("bull" . "*") ("mdash" . "--") ("ndash" . "-") ("laquo" . "<<")
          ("raquo" . ">>") ("hellip" . "...") ("rsquo" . "'") ("lsquo" . "'") ("ldquo" . "\"") ("rdquo" . "\"")))

;;; Latin-1 160 to 255 in the characters that every Genera font has.
(defvar *web-latin-1*
        '#(" " "!" "c" "L" "*" "Y" "|" "S" "\"" "(c)" "a" "<<" "-" "-" "(R)" "-" "o" "+-" "2" "3" "'" "u" "P" "-"
           "," "1" "o" ">>" "1/4" "1/2" "3/4" "?" "A" "A" "A" "A" "A" "A" "AE" "C" "E" "E" "E" "E" "I" "I" "I" "I"
           "D" "N" "O" "O" "O" "O" "O" "x" "O" "U" "U" "U" "U" "Y" "Th" "ss" "a" "a" "a" "a" "a" "a" "ae" "c" "e"
           "e" "e" "e" "i" "i" "i" "i" "d" "n" "o" "o" "o" "o" "o" "/" "o" "u" "u" "u" "u" "y" "th" "y"))

(defun web-code-string (code)
  (cond ((null code) "")
        ((<= 160 code 255) (aref *web-latin-1* (- code 160)))
        ((< 31 code 127) (string (code-char code)))
        (t " ")))

(defun web-decode (text start end)
  "TEXT from START to END with entities and high characters replaced."
  (with-output-to-string (out)
    (loop with i = start while (< i end) do
      (let* ((c (char text i)) (semi (and (char= c #\&) (position #\; text :start i :end (min end (+ i 10))))))
        (cond (semi
               (let* ((name (subseq text (1+ i) semi))
                      (entry (cdr (assoc name *web-entities* :test #'string=))))
                 (write-string (cond (entry)
                                     ((and (> (length name) 1) (char= (char name 0) #\#))
                                      (web-code-string (parse-integer name :start 1 :junk-allowed t)))
                                     ((and (> (length name) 3) (alpha-char-p (char name 0))) (string (char name 0)))
                                     (t ""))
                               out))
               (setq i (1+ semi)))
              ((< 126 (char-code c) 256) (write-string (web-code-string (char-code c)) out) (incf i))
              (t (write-char c out) (incf i)))))))

(defun web-tag-name (html start end)
  (let ((stop (or (position-if #'(lambda (c) (member c '(#\space #\tab #\return #\linefeed #\/)))
                               html :start (min end (1+ start)) :end end) end)))
    (string-upcase (subseq html start stop))))

(defun web-attribute (html start end name)
  "The value of attribute NAME in the tag text of HTML from START to END, or NIL."
  (loop with key = (string-append name "=") with from = start
        for at = (search key html :start2 from :end2 end :test #'char-equal)
        while at do
    (if (and (> at start) (alphanumericp (char html (1- at))))
        (setq from (1+ at))
        (let* ((v (+ at (length key))) (q (and (< v end) (char html v))))
          (return (if (member q '(#\" #\'))
                      (web-decode html (1+ v) (or (position q html :start (1+ v) :end end) end))
                      (web-decode html v (or (position-if #'(lambda (c) (member c '(#\space #\tab #\return #\linefeed)))
                                                          html :start v :end end) end))))))))

(defparameter *web-styles*
              '(("H1" nil :bold :very-large) ("H2" nil :bold :larger) ("H3" nil :bold :larger) ("H4" nil :bold nil)
                ("B" nil :bold nil) ("STRONG" nil :bold nil) ("TH" nil :bold nil) ("I" nil :italic nil)
                ("EM" nil :italic nil) ("CITE" nil :italic nil) ("PRE" :fix nil nil) ("TT" :fix nil nil)
                ("CODE" :fix nil nil)))

(defun web-render (html base stream)
  "Lays out HTML on STREAM, a dynamic window."
  (let ((styles nil) (link nil) (margin 0) (pre nil) (space nil) (blank t) (n (length html)) (i 0))
    (labels ((at-margin () (when blank (send stream :increment-cursorpos (* margin 24) 0 :pixel) (setq blank nil)))
             (break-line () (unless blank (terpri stream)) (setq blank t space nil))
             (paragraph () (break-line) (send stream :increment-cursorpos 0 6 :pixel))
             (put (string)
               (flet ((body ()
                        (if link
                            (dw:with-output-as-presentation (:stream stream :object link :type 'web-address
                                                             :single-box t)
                              (scl:with-underlining (stream) (write-string string stream)))
                            (write-string string stream))))
                 (let ((s (find-if #'identity styles)))
                   (if s
                       (scl:with-character-style ((cdr s) stream :bind-line-height t) (put-fitted string #'body))
                       (put-fitted string #'body)))))
             (put-fitted (string body)
               (let ((width (send stream :string-length string)))
                 (when (and (not blank)
                            (> (+ (send stream :read-cursorpos :pixel) width 16) (send stream :inside-width)))
                   (break-line))
                 (if blank (at-margin) (when space (write-char #\space stream)))
                 (setq space nil)
                 (funcall body)))
             (text (string)
               (if pre
                   (loop with from = 0
                         for nl = (position-if #'(lambda (c) (member c '(#\return #\linefeed))) string :start from)
                         do (when (> (or nl (length string)) from) (setq space nil) (put (subseq string from nl)))
                         while nl do (when blank (setq blank nil)) (break-line) (setq from (1+ nl)))
                   (loop with from = 0 with end = (length string)
                         while (< from end) do
                     (let ((c (char string from)))
                       (if (member c '(#\space #\tab #\return #\linefeed))
                           (setq space t from (1+ from))
                           (let ((stop (or (position-if #'(lambda (c) (member c '(#\space #\tab #\return #\linefeed)))
                                                        string :start from) end)))
                             (put (subseq string from stop)) (setq from stop)))))))
             (skip-to (closing)
               (setq i (let ((at (search closing html :start2 i :test #'char-equal)))
                         (if at (min n (1+ (or (position #\> html :start at) n))) n))))
             (tag (name start end)
               (let ((style (cdr (assoc (string-left-trim "/" name) *web-styles* :test #'string=))))
                 (when (member name '("H1" "H2" "H3" "H4" "/H1" "/H2" "/H3" "/H4" "P" "PRE" "/PRE" "TABLE" "/TABLE"
                                      "UL" "/UL" "OL" "/OL" "BLOCKQUOTE" "/BLOCKQUOTE" "FORM" "DL" "/DL")
                               :test #'string=)
                   (paragraph))
                 (when style
                   (if (char= (char name 0) #\/)
                       (let ((at (position (subseq name 1) styles :key #'car :test #'equal)))
                         (when at (setq styles (nthcdr (1+ at) styles))))
                       (push (cons name style) styles)))
                 (cond ((member name '("SCRIPT" "STYLE" "NOSCRIPT") :test #'string=) (skip-to (string-append "</" name)))
                       ((member name '("BR" "/TR" "/DIV" "OPTION" "DT" "/LI" "/DT" "/DD" "/CENTER") :test #'string=)
                        (break-line))
                       ((member name '("TD" "TH") :test #'string=) (unless blank (setq space t)))
                       ((string= name "PRE") (setq pre t))
                       ((string= name "/PRE") (setq pre nil))
                       ((member name '("UL" "OL" "BLOCKQUOTE") :test #'string=) (incf margin))
                       ((member name '("/UL" "/OL" "/BLOCKQUOTE") :test #'string=) (setq margin (max 0 (1- margin))))
                       ((member name '("LI" "DD") :test #'string=)
                        (break-line) (when (string= name "LI") (put "*") (setq space t)))
                       ((string= name "HR") (break-line) (put (make-string 60 :initial-element #\-)) (break-line))
                       ((string= name "TITLE")
                        (let ((stop (or (search "</title" html :start2 i :test #'char-equal) i)))
                          (scl:with-character-style ('(nil :italic nil) stream)
                            (text (web-decode html i stop)))
                          (skip-to "</title") (paragraph)))
                       ((string= name "A")
                        (let ((ref (web-attribute html start end "HREF")))
                          (setq link (and ref (web-url-join base ref)))))
                       ((string= name "/A") (setq link nil))
                       ((member name '("IMG" "AREA") :test #'string=)
                        (let ((alt (web-attribute html start end "ALT"))
                              (ref (and (string= name "AREA") (web-attribute html start end "HREF"))))
                          (when ref (setq link (web-url-join base ref)))
                          (cond ((and alt (string/= "" (string-trim " " alt))) (text (if (find #\[ alt) alt (string-append "[" alt "]"))))
                                ((or ref (and link (string= name "IMG"))) (text "[picture]")))
                          (when ref (setq link nil space t))))
                       ((string= name "FRAME")
                        (let ((ref (web-attribute html start end "SRC")))
                          (when ref
                            (setq link (web-url-join base ref))
                            (text (format nil "[Frame ~a]" (or (web-attribute html start end "NAME") ref)))
                            (setq link nil) (break-line))))))))
      (loop while (< i n) do
        (let ((c (char html i)) (next (and (< (1+ i) n) (char html (1+ i)))))
          (cond ((and (char= c #\<) (<= (+ i 4) n) (string= "<!--" html :start2 i :end2 (+ i 4)))
                 (setq i (let ((at (search "-->" html :start2 i))) (if at (+ at 3) n))))
                ((and (char= c #\<) next (or (alpha-char-p next) (member next '(#\/ #\!))))
                 (let ((end (or (position #\> html :start i) n)) (start (1+ i)))
                   (setq i (min n (1+ end)))
                   (tag (web-tag-name html start end) start end)))
                (t (let ((stop (or (position #\< html :start (1+ i)) n)))
                     (text (web-decode html i stop)) (setq i stop))))))
      (break-line))))

(defun web-normalize (address)
  (let* ((a (string-trim '(#\space) address))
         (a (if (search "://" a) a (string-append "http://" a))))
    (if (position #\/ a :start (min (length a) 7)) a (string-append a "/"))))

(defun show-web-page (address &optional (stream *standard-output*) (remember t))
  (let* ((address (web-normalize address))
         (html (with-output-to-string (s) (http:show-url address :stream s))))
    (when (and remember *web-page-current* (string/= address *web-page-current*))
      (push *web-page-current* *web-page-history*))
    (setq *web-page-current* address)
    (send stream :clear-history)
    (scl:with-character-style ('(nil :bold nil) stream) (write-string address stream))
    (write-string "    " stream)
    (when *web-page-history*
      (dw:with-output-as-presentation (:stream stream :object (first *web-page-history*) :type 'web-address
                                       :single-box t)
        (scl:with-underlining (stream) (write-string "Back" stream))))
    (terpri stream) (terpri stream)
    (scl:with-character-style ('(:swiss :roman :normal) stream) (web-render html address stream))
    (values)))

(cp:define-command (com-show-web-page :command-table "Global" :name "Show Web Page")
    ((address 'web-address :prompt "address" :default (or *web-page-current* *web-page-home*)))
  (if (and *web-page-history* (equal address (first *web-page-history*)))
      (progn (pop *web-page-history*) (show-web-page address *standard-output* nil))
      (show-web-page address)))

(dw:define-presentation-to-command-translator show-web-page-by-mouse
    (web-address :gesture :left :documentation "Show this web page")
    (address)
  `(com-show-web-page ,address))

;;; The welcome text.  Every underlined line is a command presentation: the mouse runs it, and the Listener
;;; shows the command as if it had been typed.

;;; A demo runs in the Listener's own process.  Select L hides the demo's window but does not end the demo, and
;;; then nothing reads the keys of the Listener.  So a demo ends when its Listener is selected again.

(defun run-until-reselected (function window)
  (let ((process scl:*current-process*) (tag (list 'demo)) (running t))
    (scl:process-run-function "Display hack watcher"
      #'(lambda ()
          (loop with away = nil and back = 0
                while running
                do (sleep 1/4)
                   (cond ((not (eq tv:selected-window window)) (setq away t back 0))
                         (away (incf back)))
                   ;; Twice, for a demo that is on its way out by itself.
                   (when (and running (> back 1))
                     (scl:process-interrupt process #'(lambda () (when running (throw tag nil))))
                     (return)))))
    (catch tag
      (unwind-protect (funcall function)
        (setq running nil)))))

;;; The test is EQUALP because it also sees the older input of the Listener, and that is not only strings.

(cp:define-command (com-run-display-hack :command-table "Global" :name "Run Display Hack")
    ((name `((dw:member-sequence ,(mapcar #'first hacks:*demo-alist*) :test equalp))
           :prompt "hack"))
  (let ((demo (assoc name hacks:*demo-alist* :test #'string-equal)))
    (when demo
      (run-until-reselected #'(lambda () (eval (getf (rest demo) :value))) *terminal-io*)))
  (values))

(defparameter *museum-guide*
  '(("Look around"
     ((com-show-web-page "http://www.yahoo.com/") "Read the web of the 1990s in the Listener; click any underlined link" "Web pages")
     ((si:com-select-activity "Document Examiner") "The online manual, a hypertext library from 1985")
     ((si:com-select-activity "Editor") "Zmacs, the editor whose every command is Lisp you can change")
     ((si:com-select-activity "Flavor Examiner") "Browse the classes and methods the whole system is made of")
     ((si:com-select-activity "Peek") "Processes, windows, network and memory, live"))
    ("Display hacks"
     ((com-run-display-hack "Life") "Conway's game of Life")
     ((com-run-display-hack "Munching Squares") "The PDP-1 classic")
     ((com-run-display-hack "Worm") "Fractal worm paths")
     ((com-run-display-hack "Crock") "A wall clock")
     ((com-run-display-hack "Abacus") "Upward compatibility with primitive computers"))))

(defun show-museum-guide (&optional (stream *standard-output*))
  (send stream :clear-history)
  (terpri stream)
  (scl:with-character-style ('(:swiss :bold-italic :very-large) stream) (write-string "Symbolics Genera 8.3" stream))
  (terpri stream) (terpri stream)
  (scl:with-character-style ('(:swiss :roman :normal) stream)
    (dolist (line '("This is a Lisp Machine. The processor runs Lisp, and so does everything you see: the windows, the"
                    "editor, the network and the file system are one Lisp program that you can open and change."
                    ""
                    "Type a command such as Show Directory, or a Lisp form such as (+ 1 2), and press Return."
                    "Whatever the machine has printed stays alive: point at it and look at the bottom of the screen."))
      (write-line line stream)))
  (dolist (group *museum-guide*)
    (terpri stream)
    (scl:with-character-style ('(:swiss :bold :normal) stream) (write-line (first group) stream))
    (dolist (item (rest group))
      (destructuring-bind (command text &optional label) item
        (send stream :increment-cursorpos 24 0 :pixel)
        (dw:with-output-as-presentation (:stream stream :object command :type 'cp:command :single-box t)
          (scl:with-character-style ('(:swiss :roman :normal) stream)
            (scl:with-underlining (stream) (write-string (or label (second command)) stream))))
        (multiple-value-bind (x y) (send stream :read-cursorpos :pixel)
          (declare (ignore x)) (send stream :set-cursorpos 190 y :pixel))
        (scl:with-character-style ('(:swiss :roman :normal) stream) (write-string text stream))
        (send stream :increment-cursorpos 0 5 :pixel)
        (terpri stream))))
  (terpri stream)
  (scl:with-character-style ('(:swiss :roman :normal) stream)
    (write-line "End leaves a display hack. Select L brings you back to this window. Show Museum Guide prints this page again." stream))
  (terpri stream)
  (values))

(cp:define-command (com-show-museum-guide :command-table "Global" :name "Show Museum Guide") ()
  (show-museum-guide))
