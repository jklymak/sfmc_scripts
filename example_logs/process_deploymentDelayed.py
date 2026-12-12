import logging
import os
import pyglider.ncprocess as ncprocess
import cproofutils.plotting as cpplot
import cproofutils.plotcalvertmap as calmap
import pyglider.slocum as slocum
from pyglider.utils import _get_glider_name_slocum
from pathlib import Path
import locale
import cproofutils.utils as cputils

logging.basicConfig(level='INFO')
locale.setlocale(locale.LC_ALL, 'en_US.UTF-8')

_log = logging.getLogger('process_deploymentDelayed')

binarydir  = './delayed_raw/'
cacdir     = './cac/'
sensorlist = './dfo-hal1002_sensors.txt'
deploymentyaml = './deploymentRealtime.yml'
l1tsdir    = './L0-timeseries/'
profiledir = './L0-profiles/'
griddir    = './L0-gridfiles/'
plottingyaml = './plottingconfig.yml'
dbdreadersearch = '*.[e|d]cd'
#scisuffix    = 'ebd'
#glidersuffix = 'dbd'
fnamesuffix = '_delayed'
navigationyaml = ['./deploymentRealtime.yml', './deploymentNavigation.yml']
navigationyamlGPS = ['./deploymentRealtime.yml', './deploymentNavigationGPS.yml']
navtsdir = 'Nav-timeseries'

glider, mission, slocum_glider = _get_glider_name_slocum(Path.cwd())

# remove some bad files...
rmfiles = ['./delayed_raw/03130225.ecd', './delayed_raw/03130225.dcd']

for f in rmfiles:
    if os.path.exists(f):
        os.remove(f)

if True:
    # turn *.EBD and *.DBD into level-1 timeseries netcdf file
    if True:
        outname = slocum.binary_to_timeseries(binarydir, cacdir, l1tsdir,
            deploymentyaml, search=dbdreadersearch,
            profile_filt_time=20, profile_min_time=100,
            fnamesuffix=fnamesuffix,
            replace_attrs={'data_mode':'P'})
    else:
        outname = f'{l1tsdir}/{mission}_delayed.nc'
    if True:
        outname_adjusted= cputils.apply_CT_realtime(outname, deploymentyaml, f'{l1tsdir}/{mission}_adjusted.nc')
    else:
        outname_adjusted = f'{l1tsdir}/{mission}_adjusted.nc'

print('Done merge')

if False:
    # outname = 'L0-timeseries/dfo-hal1002-20240723_delayed.nc'
    # make profile netcdf files for ioos gdac...
    # os.system(f'rm {profiledir}/*.nc')
    ncprocess.extract_timeseries_profiles(outname, profiledir, deploymentyaml)

if True:
    # outname = 'L0-timeseries/dfo-hal1002-20240723_delayed.nc'
    # make grid of dataset....
    _log.info(f'Making vertically binned grid from timeseries {outname_adjusted}')
    outname2 = ncprocess.make_gridfiles(outname_adjusted, griddir, deploymentyaml,
        fnamesuffix='_adjusted', starttime='2025-01-01')
    _log.info('Done making gridfile')

if True:
    # outname2 = 'L0-gridfiles/dfo-hal1002-20250701_grid_delayed.nc'
    cpplot.grid_plots(outname2, plottingyaml)
    cpplot.anomaly_plots(outname2, plottingyaml)
    cpplot.timeseries_plots(outname_adjusted, plottingyaml)
    calmap.plotCalvertMissionMap()

if True:

    outnameNav = slocum.binary_to_timeseries(binarydir, cacdir, navtsdir,
        navigationyaml, search=dbdreadersearch,
        profile_filt_time=400, profile_min_time=100, fnamesuffix='_nav_delayed',
        replace_attrs={'data_mode':'P'})
    _log.info('Done processing navigation')

