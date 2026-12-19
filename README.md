# Shock Graph
This is the package for intrinsic shock computation, extracted from Maruthi's version in lemsvxl.
The code has been tested on Brown University Oscars CCV server (Linux Red Hat).

## Dependency
[VXL-1.18.0-patch](https://github.com/C-H-Chien/vxl) is the only dependency. Note that the patch version is massively different from the original VXL version 1.18.0 for the support of the shock graph code. Please follow the [build instructions](https://github.com/C-H-Chien/vxl?tab=readme-ov-file#building-on-brown-ccv-oscars) to get VXL ready for the use of the shock graph code.

## Build and Compilation
Once VXL is ready, follow the standard build process to build the shock graph code:
```
mkdir build && cd build
cmake .. -DVXL_DIR=/path/to/your/vxl-1.18.0-patch/built/folder
make -j{nproc}
```
where `/path/to/your/vxl-1.18.0-patch/built/folder` is the directory where your vxl-1.18.0-patch is built. Alternatively, use `ccmake ..` to specify your vxl built folder. Note that `{nproc}` can be any integer dependening on the number of (CPU) cores in use, but it is recommended to use no more than 2 to avoid compilation conflict from parallel threads.

When the compilation is successful, the primary executive file ``dbsk2d_ishock_esf_computation`` will be shown under `build/`.

## Usage
Run the commands below from the repository root.

### Toy Example

The sample image, contour file (`.cemv`) (can be generated from both the [Curve-Fragment-Extraction-from-Image](https://github.com/Brown-LEMS/Curve-Fragment-Extraction-from-Image) repo and the [topological-contour-graph-extraction](https://github.com/Brown-LEMS/TCG_Contour_Extraction) repo), and configuration file are in `toy_example_data/`. Before running the example, open `toy_example_data/101085.xml` and make sure `input_object_dir` and `output_shock_folder` point to the `toy_example_data/` directory in your checkout. The sample XML contains absolute paths, which may need to be changed. If you use different input files, update `input_object_name`, `input_image_extention`, and `input_contour_extention` to match their names and extensions.

Run the shock graph code using
```bash
./build/dbsk2d_ishock_esf_computation -x toy_example_data/101085.xml
```
If `output_shock_folder` is set to `toy_example_data/`, the output shock graph file is `toy_example_data/101085_se_tcg.esf`.

### Visualization

Run the python visualization code under `vis/` to overlay the computed shock graph onto the source image:
```bash
python3 vis/shock_vis_main.py \
  --image toy_example_data/101085.jpg \
  --cemv toy_example_data/101085_se_tcg.cemv \
  --esf toy_example_data/101085_se_tcg.esf \
  --save doc/shock_overlay.png
```
The resulting shock graph overlay is shown below.

<img src="doc/shock_overlay.png" alt="Shock graph overlay" width="310">
