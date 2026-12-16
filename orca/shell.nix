# Tools for orca/build_bundle.py: `nix-shell orca/shell.nix --run "python3 orca/build_bundle.py --check"`
{ pkgs ? import <nixpkgs> { } }:
pkgs.mkShell {
  packages = [
    pkgs.python3
    pkgs.orca-slicer
  ];
}
