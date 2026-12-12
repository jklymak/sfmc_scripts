import datetime
import logging
import os
import pyglider.ncprocess as ncprocess
import cproofutils.plotting as cpplot
import cproofutils.plotcalvertmap as calmap
import cproofutils.plotLine as lmap
import cproofutils.utils as cputils
from cproofutils.utils import upload_ioos
from pyglider.utils import _any_newer, _get_glider_name_slocum
import pyglider.slocum as slocum

import locale
import numpy as np
from pathlib import Path

logging.basicConfig(level='INFO')
locale.setlocale(locale.LC_ALL, 'en_US.UTF-8')
_log = logging.getLogger(__name__)

# This and the proper mission map are all that really needs to get set.
ioosdeployment =  None
# # ioosdeployment =  'dfo-hal1002-20261103T0000'  # Uncomment after manual deployment registration  # Uncomment after manual deployment registration  # Uncomment after manual deployment registration

glider, mission, slocum_glider = _get_glider_name_slocum(Path.cwd())
starttime = mission[-8:-4] + '-' + mission[-4:-2] + '-'
starttime = starttime + f'{int(mission[-2:]):02d}'
starttime = datetime.datetime.strptime(starttime, "%Y-%m-%d") - datetime.timedelta(hours=24)
_log.info(f'Processing {glider} {mission} starting at {starttime}')

binarydir  = './realtime_raw/'
cacdir     = './cac/'
sensorlist = f'./{glider}_sensors.txt'
# dbdreadersearch = '*.[t|s]cd'
dbdreadersearch = '*.[t|s]bd'

deploymentyaml = './deploymentRealtime.yml'
l1tsdir    = './L0-timeseries/'
profiledir = './L0-profiles/'
griddir    = './L0-gridfiles/'

# navigation files capture what is on glider:
navigationyaml = ['./deploymentRealtime.yml', './deploymentNavigation.yml']
navtsdir = './Nav-timeseries/'
plottingyaml = './plottingconfig.yml'


dockserver = f'/home/cproof/processing/slocum_dockserver/{slocum_glider}/'

if True:
    os.system(f'rsync -av --delete {dockserver}/from-glider/ {binarydir}')
    # for this deployment we have to remvoe some old files as they were not cleared...
    path = Path(binarydir)
    for file in path.iterdir():
        file_mod_time = datetime.datetime.fromtimestamp(file.stat().st_mtime)
        # Delete the file if it's older than the cutoff_date
        if file_mod_time < starttime:
            file.unlink()

    os.system(f'rsync -av {dockserver}/from-glider/*.cac ' + cacdir)
    os.system(f'rsync -av {dockserver}/gliderState.xml ./')
    os.system(f'rsync -av --delete {dockserver}/logs/ ./logs')

    # remove some bad files
    os.system(f'rm {binarydir}/02640137*')
    os.system(f'rm {binarydir}/02640152*')
    os.system(f'rm {binarydir}/02640154*')
    os.system(f'rm {binarydir}/0264015*')

    #os.system(f'rm {binarydir}/0250*')
    #os.system(f'rm {binarydir}/0251*')


outname = f'L0-timeseries/{mission}.nc'

if True and _any_newer(binarydir, outname):
    _log.info(f'New binary data - doing {glider} {mission}:')
    if True:
        # turn *.EBD and *.DBD into level-1 timeseries netcdf file
        outname = slocum.binary_to_timeseries(binarydir, cacdir, l1tsdir,
            deploymentyaml, search=dbdreadersearch,
            profile_filt_time=400, profile_min_time=100)
        _log.info(f'Done processing {outname}')
        outname_adjusted= cputils.apply_CT_realtime(outname, deploymentyaml, f'{l1tsdir}/{mission}_adjusted.nc')

    if True:
        # make profile netcdf files for ioos gdac...
        _log.info('Extracting profiles from timeseries')
        ncprocess.extract_timeseries_profiles(outname_adjusted, profiledir, deploymentyaml)

    if ioosdeployment:
        upload_ioos(profiledir, ioosdeployment)

    if True:
        # make grid of dataset....
        _log.info('Making vertically binned grid from timeseries')
        outname2 = ncprocess.make_gridfiles(outname_adjusted, griddir, deploymentyaml, dz=10)

    if True:
        outnameNav = slocum.binary_to_timeseries(binarydir, cacdir, navtsdir,
            navigationyaml, search=dbdreadersearch,
            profile_filt_time=400, profile_min_time=100, fnamesuffix='_nav')
        _log.info('Done processing navigation')

    if True:
        _log.info('Making plots')
        cpplot.timeseries_plots(outname_adjusted, plottingyaml)
        cpplot.grid_plots(outname2, plottingyaml)
        cpplot.anomaly_plots(outname2, plottingyaml)
        cpplot.overview_plot(outname2, plottingyaml)
        cpplot.compare_nav(outnameNav, othermissions=['dfo-hal1002-20250819', 'dfo-hal1002-20250701', 'dfo-hal1002-20250506', 'dfo-hal1002-20251201', 'dfo-hal1002-20260127', 'dfo-hal1002-20260413'])
        lmap.plotMissionMap(deploymentyaml, starttime=starttime)


else:
    _log.info(f'{outname} newer than any files in {binarydir}; not doing any further processing')
#    lpmap.plotLinePMissionMap()






