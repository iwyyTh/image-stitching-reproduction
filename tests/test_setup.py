def test_environment():
    import cv2
    import matplotlib
    import numpy
    import pandas
    import scipy
    import skimage
    import yaml

    assert cv2.SIFT_create() and all([numpy, pandas, scipy, matplotlib, skimage, yaml])
