# Main Launch program within UOFast to initialize connections and start FASTApi server.
# (c) UOFast
#
#


from ast import Str
from socket import socket
from fastapi import FastAPI, HTTPException
from typing import List, Optional
from pydantic import BaseModel
import uvicorn
from UOFast.gsocketpool.pool import Pool
import json
import uopy
from UOFast.UOClasses.UOFastConfig import uofastconfiguration
from UOFast.UOClasses.UOFastDataArray import *
from UOFast.gsocketpool.connection import m_connection
from fastapi.openapi.utils import get_openapi
#load UOFast.cfg params

class UOFastServer():
    
    def __init__(self):
        self.configparams = uofastconfiguration()
        self.app = FastAPI()

        #pool = None
        self.options = dict(user=self.configparams.UOuser, pw=self.configparams.UOpassword)

        #this is where the magic happens
        self.pool = Pool(m_connection, self.options, initial_connections=self.configparams.initial_connections, 
                    max_connections=self.configparams.max_connections, 
                    reap_interval=self.configparams.reap_interval)


        @self.app.on_event("shutdown")
        def shutdown_event():
            """very important for a clean shutdown and clear Pool sessions"""
            for conn in self.pool._pool: 
                conn.close()
                    
        @self.app.get('/UOFast')
        def uofast_process(multi_svr_object : multi_svr_object):
            print("multi_svr_object",multi_svr_object)

            try:
                print("Params",multi_svr_object.ProcessParams)
                #multi_svr_object.ProcessParams = json.loads(multi_svr_object.ProcessParams)
                UOFast = self._callsubroutine(multi_svr_object.ProcessName, multi_svr_object.ProcessParams.getString())
            except Exception as e:
                raise HTTPException(status_code=418, detail=str(e))
                #FastMVApi = None

            return {'UOFast': UOFast}

        @self.app.post('/UOFast')
        def uofast_process(multi_svr_object : multi_svr_object):
            print("multi_svr_object",multi_svr_object)

            try:
                print("Params",multi_svr_object.ProcessParams)
                #multi_svr_object.ProcessParams = json.loads(multi_svr_object.ProcessParams)
                UOFast = self._callsubroutine(multi_svr_object.ProcessName, multi_svr_object.ProcessParams.getString())
            except Exception as e:
                raise HTTPException(status_code=418, detail=str(e.detail))
                #FastMVApi = None

            return {'UOFast': UOFast}

        @self.app.post('/UOFile/{FileName}')
        def uofast_file_process(FileName :str):
            print("multi_svr_object",FileName)

            try:
                print("Params",FileName)
                #multi_svr_object.ProcessParams = json.loads(multi_svr_object.ProcessParams)
                UOFast = self._uogetfile(FileName)
            except Exception as e:
                raise HTTPException(status_code=418, detail=str(e.detail))
                #FastMVApi = None

            return UOFast

        @self.app.post('/UODFile')
        def uofast_file_process(FileName :file_dict_obj):
            file_name=FileName.file_name
            file_dict=FileName.dict_fields

            try:
                print("Params",str(FileName))
                #multi_svr_object.ProcessParams = json.loads(multi_svr_object.ProcessParams)
                UOFast = self._uogetfilewithdict(FileName)
            except Exception as e:
                raise HTTPException(status_code=418, detail=str(e.detail))
                #FastMVApi = None

            return UOFast

        @self.app.get('/UOFile/{FileName}')
        def uofast_file_process(FileName :str):
            print("multi_svr_object",FileName)

            try:
                print("Params",FileName)
                #multi_svr_object.ProcessParams = json.loads(multi_svr_object.ProcessParams)
                UOFast = self._uogetfile(FileName)
            except Exception as e:
                raise HTTPException(status_code=418, detail=str(e.detail))
                #FastMVApi = None

            return UOFast
            
        @self.app.get('/UOFile/{FileName}/{recID}')
        def uofast_file_process_by_id(FileName :str, recID: str):
            print("multi_svr_object",FileName)

            try:
                print("Params",FileName)
                #multi_svr_object.ProcessParams = json.loads(multi_svr_object.ProcessParams)
                UOFast = self._uogetfilebyid(FileName, recID)
            
            except Exception as e:
                raise HTTPException(status_code=418, detail=str(e.detail))
                #FastMVApi = None

            return UOFast

        @self.app.post('/UODFile/{FileName}/{recID}')
        def uofast_file_process_by_id(FileName :str, recID: str, file_dict: List[str] = None):
            print("multi_svr_object",FileName)

            try:
                print("Params",FileName)
                #multi_svr_object.ProcessParams = json.loads(multi_svr_object.ProcessParams)
                UOFast = self._uogetfilebyidwithdict(FileName, recID, file_dict)
            except Exception as e:
                raise HTTPException(status_code=418, detail=str(e.detail))
                #FastMVApi = None

            return UOFast

        @self.app.get('/UODFile/{FileName}/{recID}')
        def uofast_file_process_by_id(FileName :str, recID: str, file_dict: List[str] = None):
            print("multi_svr_object",FileName)

            try:
                print("Params",FileName)
                #multi_svr_object.ProcessParams = json.loads(multi_svr_object.ProcessParams)
                UOFast = self._uogetfilebyidwithdict(FileName, recID, file_dict)
            except Exception as e:
                raise HTTPException(status_code=418, detail=str(e.detail))
                #FastMVApi = None

            return UOFast
        
        '''
        def custom_openapi():
            if self.app.openapi_schema:
                return self.app.openapi_schema
            self.app.openapi_schema = get_openapi(
                title="UOFast API",
                version="1.1.0",
                description="Restful connection pooling service for U2 databases, built on Python, FastAPI, uopy \n ( uopy, U2 database are registered trademarks of Rocket software. )", 
                routes=self.app.routes,
            )
            
            #self.app.openapi_schema = self.openapi_schema
            return self.app.openapi_schema

        
        self.app.openapi = custom_openapi()'''

    def _callsubroutine(self, Processname, Processparams):
        retVars=""
        mstring = ""
        print("Call subroutine",Processname,Processparams)
        try:
            with self.pool.connection() as conn:
                subcount=0
                errVars=""
                sub = uopy.Subroutine(Processname, 3, session=conn.socket)
                conn.logger_info("params" + Processparams)
                sub.args[0] = Processparams
                sub.args[1] = retVars
                sub.args[2] = errVars
                conn.logger_info("BEGIN Calling Subroutine ..." + Processname)
                conn.logger_info("Params=" + str(Processparams))
                sub.call()
                retVars = str(sub.args[1]) #OUTVALS
                errVars = sub.args[2]  #ERRVALS
                print("errors returned ", str(errVars))            
                if str(errVars) != "":
                    if str(errVars[0]) != "":
                        errVars = str(errVars).replace(dataconstants.VM, "")
                        raise HTTPException(status_code=418, detail=str(errVars))
                        #raise Exception(str(errVars[0]))
                conn.logger_info("END Calling Subroutine ..." + Processname)
                #Now parse the return object            
                mstring = mrecord()
                mstring.populateArray(retVars)

        except Exception as e:
            retVars = ""
            print("Error calling sub ", str(e))
            raise HTTPException(status_code=418, detail=str(e.detail))   
        
        return mstring

    def _uogetfile(self, FileName):
        print("Call _uogetfile",str(FileName))
        filerecords = []
        try:
            with self.pool.connection() as conn:
                subcount=0
                errVars=""
                conn.logger_info("BEGIN Reading file ..." + FileName)
                ### Call get file routine
                ###
                uofile = uopy.File(FileName,None,session=conn.socket)
                id_list = uopy.List(0,session=conn.socket).select(uofile).read_list()
                
                #filerecords = uofile.read_records(id_list)[3]
                for x in id_list:
                    rec = str(uofile.read(x))
                    mstring = mdatarecord()
                    mstring.populateArray(rec)
                    print("Reading record if from file " + FileName, str(x))
                    mstring.key_id = str(x)
                    filerecords.append(mstring)
                #print("errors returned ", str(errVars))            
            
                conn.logger_info("END Reading file ..." + FileName)
            
        except Exception as e:
            retVars = ""
            print("Error calling FileRead " + FileName, str(e))
            raise HTTPException(status_code=418, detail=str(e.detail))   
               
        return filerecords

    def _read_record_with_dict(self, uofile, record_id, file_dict, file_name):
        rec = uofile.read_named_fields(record_id, file_dict)
        rec_list = rec[3][0]
        my_dict = dict(zip(file_dict, rec_list))
        my_dict['_recID'] = str(record_id)
        my_dict['_COLLECTION'] = file_name
        print(f"Reading record {record_id} from file {file_name}")
        return my_dict


    def _uogetfilewithdict(self, FileName : file_dict_obj):
        print("Call _uogetfile",str(FileName.file_name))
        file_name=FileName.file_name
        file_dict=FileName.dict_fields
        filerecords = []
        try:
            with self.pool.connection() as conn:
                subcount=0
                errVars=""
                conn.logger_info("BEGIN Reading file ..." + file_name)
                conn.logger_info("Processing dict " + str(file_dict))

                ### Call get file routine
                ###
                uofile = uopy.File(file_name,None,session=conn.socket)
                id_list = uopy.List(0,session=conn.socket).select(uofile).read_list()
                
                #filerecords = uofile.read_records(id_list)[3]
                for record_id in id_list:
                    my_dict = self._read_record_with_dict(uofile, record_id, file_dict, file_name)
                    filerecords.append(my_dict)
                
                conn.logger_info("END Reading file ..." + file_name)
            
        except Exception as e:
            retVars = ""
            print("Error calling FileRead " + FileName, str(e))
            raise HTTPException(status_code=418, detail=str(e.detail))   
        
        
        return filerecords

    def _uogetfilebyidwithdict(self, FileName : file_dict_obj, recID):
        print("Call _uogetfile",str(FileName.file_name))
        file_name=FileName.file_name
        file_dict=FileName.dict_fields
        filerecords = []
        try:
            with self.pool.connection() as conn:
                subcount=0
                errVars=""
                conn.logger_info("BEGIN Reading file ..." + file_name)
                conn.logger_info("Processing dict " + str(file_dict))

                ### Call get file routine
                ###
                uofile = uopy.File(file_name,None,session=conn.socket)
                
                my_dict = self._read_record_with_dict(uofile, recID, file_dict, file_name)
                filerecords.append(my_dict)
                
                conn.logger_info("END Reading file ..." + file_name)
            
        except Exception as e:
            retVars = ""
            print("Error calling FileRead " + FileName, str(e))
            raise HTTPException(status_code=418, detail=str(e.detail))   
        
        
        return filerecords
    
    def _uogetfilebyid(self, FileName: str, recID: str):
        print("Call _uogetfilebyid",str(FileName), str(recID))
        filerecords = []
        try:
            with self.pool.connection() as conn:
                conn.logger_info("BEGIN Reading file ..." + FileName + " rec " + recID)
                ### Call get file routine 
                uofile = uopy.File(FileName,None,session=conn.socket)
                
                rec = str(uofile.read(recID))
                mstring = mdatarecord()
                mstring.populateArray(rec)
                print("Reading record id from file " + FileName, str(recID))
                mstring.key_id = str(recID)
                filerecords.append(mstring)
                conn.logger_info("END Reading file ..." + FileName)
            
        except Exception as e:
            retVars = ""
            print("Error calling FileRead " + FileName, str(e))
            raise HTTPException(status_code=418, detail=str(e.detail))   
                
        return filerecords

    def run(self):
        # uvicorn.run(self.app, host="0.0.0.0", port=8000) #work but i wanna use 
        # reload=True which nedd to pass app in pattern "module:app"
        uvicorn.run(self.app, host="0.0.0.0", port=8200, reload=True, use_colors=False) 
                 # self.app ->  server.app


server = UOFastServer()

if __name__ == "__main__":
    server.run()