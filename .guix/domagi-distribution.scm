;;; domagi --- DuckDB-powered pangenome Swiss Army knife
;;; Copyright © 2026 Arun Isaac <arunisaac@systemreboot.net>
;;;
;;; This file is part of domagi.
;;;
;;; domagi is free software: you can redistribute it and/or modify it under the
;;; terms of the GNU General Public License as published by the Free Software
;;; Foundation, either version 3 of the License, or (at your option) any later
;;; version.
;;;
;;; domagi is distributed in the hope that it will be useful, but WITHOUT ANY
;;; WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
;;; FOR A PARTICULAR PURPOSE. See the GNU General Public License for more
;;; details.
;;;
;;; You should have received a copy of the GNU General Public License along with
;;; domagi. If not, see <https://www.gnu.org/licenses/>.

(define-module (domagi-distribution)
  #:use-module ((gnu packages elf) #:select (patchelf))
  #:use-module ((gnu packages python) #:select (python))
  #:use-module ((gnu packages python-build) #:select (python-pypa-build))
  #:use-module ((gnu packages version-control) #:select (git-minimal))
  #:use-module (guix gexp)
  #:use-module (guix packages)
  #:use-module (guix profiles)
  #:use-module (guix utils)
  #:use-module ((domagi-package) #:select (domagi)))

(define domagi-git-repo
  (local-file "../.git"
              "domagi-git-repo"
              #:recursive? #t))

(define domagi-distribution-gexp
  (with-imported-modules '((guix build utils))
    #~(begin
        (use-modules (guix build utils))

        (let ((profile #$(profile
                          (content (concatenate-manifests
                                    (list (packages->manifest (list git-minimal patchelf python-pypa-build))
                                          (package->development-manifest domagi)))))))
          (set-path-environment-variable
           "PATH" (list "bin") (list profile))
          (set-path-environment-variable
           "C_INCLUDE_PATH" (list "include") (list profile))
          (set-path-environment-variable
           "GUIX_PYTHONPATH"
           (list (string-append "lib/python"
                                #$(version-major+minor (package-version python))
                                "/site-packages"))
           (list profile)))
        ;; meson dist requires a git repo.
        (invoke "git" "clone"
                (string-append "file://" #$domagi-git-repo)
                (getcwd))
        (invoke #$(file-append python "/bin/python3") "-m" "build"
                "--no-isolation")
        (copy-recursively "dist" #$output))))

(computed-file "domagi-distribution"
               domagi-distribution-gexp)
