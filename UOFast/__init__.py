"""UOFast is a U2 UOPY based restful service which pools U2 UOPY connections and accepts GET/PUT type requests 
to U2 databases. Its based on FastAPI, gsocketpool, pydantic and uopy. 
This is an opensource sample, to demonstrate the capabilities of UOPY connectivity using a restful service.
 #U2 #uopy #sample #python #Unidata #example."""
__version__ = "0.1.3"
from .UOFastConfig import uofastconfiguration, uofastlogging
from .UOFastDataArray import uofield, dataconstants, mrecord, multi_svr_object, filedata, mdatarecord, file_dict_obj
from .UOLoader import UOLoader
from .main import *