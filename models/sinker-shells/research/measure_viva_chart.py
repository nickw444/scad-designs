"""Reproduce approximate bean nominals from VIVA's 1:1 catalogue photo.

Usage: python measure_viva_chart.py /path/to/viva-page47.webp
This is image metrology plus a shape assumption, NOT a supplier dimension table.
"""
import argparse
import hashlib
import json
from math import pi
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import find_objects, label

SOURCE = 'https://online.fliphtml5.com/biqnw/pvxs/files/large/47.webp?1632361406'
CATALOGUE = 'https://online.fliphtml5.com/biqnw/pvxs/#p=47'
# Bounding windows isolate photographs from labels, not hand-measured outlines.
BOXES = [(85,1045,215,1130), (300,1040,447,1130), (512,1030,671,1130),
         (733,1020,910,1130), (90,1260,281,1375)]
WEIGHTS = [11,17,29,37,50]
WORKING_LW = [(19,11), (23,13.5), (25.5,15), (28,16), (30.5,18)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image', type=Path)
    parser.add_argument('--page-width-mm', type=float, default=595*25.4/72,
                        help='assumed physical page width; not verified from original PDF')
    args = parser.parse_args()
    im = Image.open(args.image).convert('RGB')
    if im.size != (1179,1600):
        raise ValueError(f'expected the inspected 1179×1600 chart; got {im.size}')
    scale = im.width/args.page_width_mm
    records=[]
    for size,(box,mass,(length,width)) in enumerate(zip(BOXES,WEIGHTS,WORKING_LW),1):
        pixels=np.asarray(im.crop(box))
        components,_=label(pixels.mean(axis=2)<225)
        counts=np.bincount(components.ravel()); counts[0]=0
        sy,sx=find_objects(components)[counts.argmax()-1]
        dx,dy=sx.stop-sx.start,sy.stop-sy.start
        # Gross ellipsoid volume less an approximate full-length circular bore.
        # A different actual profile, density, bore or photographed angle alters T.
        thickness=6*(mass/.01134+pi*1.2**2*length)/(pi*length*width)
        nominal_t=round(thickness*2)/2
        records.append({'size':size,'supplier_mass_g':mass,'photo_bounds_px':[dx,dy],
                        'image_derived_LW_mm':[round(dx/scale,2),round(dy/scale,2)],
                        'working_LWT_mm':[length,width,nominal_t],
                        'inferred_T_before_rounding_mm':round(thickness,3),
                        'estimated':True})
    result={'source':CATALOGUE,'image_url':SOURCE,
            'source_sha256':hashlib.sha256(args.image.read_bytes()).hexdigest(),
            'printed_page':45,'reader_page':47,'image_size_px':list(im.size),
            'assumed_page_width_mm':args.page_width_mm,'pixels_per_mm':scale,
            'assumptions':[
                'The chart is marked 1:1; the reader metadata is 595×808.',
                '595 reader units are interpreted as PDF points: 209.903 mm width. Original PDF physical size not verified.',
                'Photographs may be oblique; these are approximate projected L/W, not caliper measurements.',
                'T is inferred using an ellipsoid, lead density .01134 g/mm³ and 2.4 mm cylindrical bore.',
                'Supplier masses are nominal. No dimensional tolerance or thickness is published.',
                'Do not equate image-estimate uncertainty with the chosen shell CAD clearance.',
            ],'beans':records}
    output=Path(__file__).with_name('viva-nominals.json')
    output.write_text(json.dumps(result,indent=2)+'\n')
    for row in records:
        print(f"#{row['size']}: {row['supplier_mass_g']} g; working {row['working_LWT_mm']} mm; estimated")
    print(output)

if __name__=='__main__': main()
