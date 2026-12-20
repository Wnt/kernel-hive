// A small, curated set of print jobs for the "Printer service" panel: raw
// PostScript sent to the printer's port 9100 through POST api/print. They ship
// in the bundle (no upload path), each well under the route's 4 MiB cap.

export interface M477Document { id: string; label: string; ps: string }

const HEAD = '%!PS-Adobe-3.0\n%%Pages: 1\n%%EndComments\n';

export const M477_DOCUMENTS: readonly M477Document[] = [
  {
    id: 'hello',
    label: 'Hello page',
    ps: `${HEAD}/Helvetica-Bold findfont 40 scalefont setfont
72 700 moveto (Hello from the museum) show
/Times-Roman findfont 18 scalefont setfont
72 660 moveto (Printed by an invited visitor on an emulated M477.) show
showpage
`,
  },
  {
    id: 'colour-bars',
    label: 'Colour bars',
    ps: `${HEAD}72 72 translate
0 0 0 setrgbcolor 0 0 moveto
gsave 0 0 1 setrgbcolor 0 0 60 400 rectfill grestore
gsave 60 0 translate 0 1 0 setrgbcolor 0 0 60 400 rectfill grestore
gsave 120 0 translate 1 0 0 setrgbcolor 0 0 60 400 rectfill grestore
gsave 180 0 translate 1 1 0 setrgbcolor 0 0 60 400 rectfill grestore
gsave 240 0 translate 0 1 1 setrgbcolor 0 0 60 400 rectfill grestore
gsave 300 0 translate 1 0 1 setrgbcolor 0 0 60 400 rectfill grestore
gsave 360 0 translate 0 0 0 setrgbcolor 0 0 60 400 rectfill grestore
showpage
`,
  },
  {
    id: 'grid',
    label: 'Alignment grid',
    ps: `${HEAD}0.5 setlinewidth 0 setgray
0 20 600 { /x exch def x 0 moveto x 792 lineto stroke } for
0 20 800 { /y exch def 0 y moveto 612 y lineto stroke } for
2 setlinewidth 306 396 150 0 360 arc stroke
showpage
`,
  },
];
