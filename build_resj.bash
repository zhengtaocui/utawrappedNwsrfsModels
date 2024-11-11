#!/usr/bin/env bash

#
# 1) edit Makefile4Src and replace the line
#
#	$(TOP_ROOF)../otherPrograms/common_libs/libs/libnetcdf.a \
#
#    with 
#
#     $(OTHERLIB)   \
#
#
# 2) exit Makefile to remove all other packages except 'common' and  'resj'
#
#     NWSRFS_MODELS = common \
#     resj
#

export OTHERINCLUDE="-I/data/shanru/soft/netcdf-install/include -I/data/shanru/soft/hdf5-install/include -I/data/shanru/soft/zlib-install/include"

export OTHERLIB="/data/shanru/soft/hdf5-install/lib/libhdf5.a /data/shanru/soft/hdf5-install/lib/libhdf5_fortran.a /data/shanru/soft/netcdf-install/lib/libnetcdf.a /data/shanru/soft/netcdf-install/lib/libnetcdff.a /data/shanru/soft/zlib-install/lib/libz.a -lcurl"

make clean
make
