ST1 — DIMENSIONED CAD DRAWINGS

The PNG sheets are 300 dpi A4 landscape. The eight-page PDF and individual PDF sheets are vector drawing exports.

The eight sheets cover the final printed components only: outer enclosure, V8 optical chamber, V5 cuvette/sensor holder, replacement OLED panel, optical-compartment lid, electronics lid, cuvette access insert and cap. Test coupons and superseded revisions are intentionally omitted.

Orthographic profiles and isometric views are derived directly from the final STL meshes in the original ST1 repository. Overall dimensions were independently checked against the mesh vertex bounds. Detailed nominal feature dimensions use the associated OpenSCAD parameters (and the mesh for the 5.3 mm LED aperture). The holder is oriented with its long, 56 mm direction vertical, hence the W x D x H order differs from its unrotated STL axes. The OLED overall height is rounded from 18.8544 mm to 18.85 mm. No printed-part measurements or manufacturing tolerances were supplied, and these were not inferred. The drawings are selected-feature documentation, not complete tolerance-controlled manufacturing drawings. They are not native Autodesk Fusion drawing documents.

The CSV records the STL bounding dimensions. The STL and SCAD files are in ../cad/. To regenerate the supplied sheets, run python hardware/drawings/render.py from the repository root with NumPy, Matplotlib and Pillow installed. It writes to hardware/drawings/.
