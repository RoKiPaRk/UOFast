# Main Launch program within UOFast to initialize connections and start FASTApi server.
# (c) UOFast
#
#


from ast import Str
from socket import socket
from uuid import uuid4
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
        
        @self.app.post('/UODFileSelectList')
        def uofast_file_process_select_list(FileSelect : file_select_object): 
            
            try:
                print("Params", str(FileSelect))
                UOFast = self._uogetfilewithselectlist(FileSelect)
            except Exception as e:
                raise HTTPException(status_code=418, detail=str(e.detail))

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

        @self.app.put('/UODFile/{FileName}/{recID}')
        def uofast_file_process_by_id_put(FileName :str, recID: str, file_data: dict):
            print("PUT UODFile", FileName, recID, file_data)
            try:
                UOFast = self._uoputfilebyidwithdict(FileName, recID, file_data)
            except Exception as e:
                raise HTTPException(status_code=418, detail=str(e.detail))
            return UOFast

        @self.app.delete('/UODFile/{FileName}/{recID}')
        def uofast_file_process_by_id_delete(FileName :str, recID: str):
            print("DELETE UODFile", FileName, recID)
            try:
                UOFast = self._uodeletefilebyid(FileName, recID)
            except Exception as e:
                raise HTTPException(status_code=418, detail=str(e.detail))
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
        
        @self.app.post('/UOCommand')
        def uofast_command_process(command_string: str):
            print("UOCommand", command_string)
            try:
                UOFast = self._uoruncommand(command_string)
            except Exception as e:
                raise HTTPException(status_code=418, detail=str(e.detail))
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
            raise HTTPException(status_code=418, detail=str(e))
        
        
        return filerecords
    
    def _uoruncommand(self, command_string: str):
        print("Call _uoruncommand", command_string)
        output = ""
        try:
            with self.pool.connection() as conn:
                conn.logger_info(f"BEGIN Running command: {command_string}")
                output = conn.socket.command(command_string)
                conn.logger_info(f"END Running command: {command_string}")
        except Exception as e:
            print(f"Error running command: {command_string}", str(e))
            raise HTTPException(status_code=418, detail=str(e.detail))
        return {"output": output}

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

    def _uoputfilebyidwithdict(self, FileName: str, recID: str, file_data: dict):
        print("Call _uoputfilebyidwithdict", FileName, recID, file_data)
        filerecords = []
        try:
            with self.pool.connection() as conn:
                conn.logger_info(f"BEGIN Writing file {FileName} rec {recID} with dict")
                uofile = uopy.File(FileName, None, session=conn.socket)

                # Read the existing record to merge or create a new one
                try:
                    existing_record = uofile.read(recID)
                except uopy.UopyError as e:
                    if "RECORD NOT FOUND" in str(e).upper():
                        existing_record = uopy.DynArray(session=conn.socket)
                    else:
                        raise

                # Update the existing_record with the new data from file_data
                for field_name, field_value in file_data.items():
                    # Assuming field_name corresponds to an attribute number or can be mapped
                    # For simplicity, let's assume field_name is an attribute number for now
                    # In a real scenario, you'd need a dictionary mapping field names to attribute numbers
                    try:
                        attr_num = int(field_name) # This is a simplification
                        existing_record[attr_num] = str(field_value)
                    except ValueError:
                        # Handle cases where field_name is not an integer (e.g., a named field)
                        # This would require a more sophisticated mapping or direct named field write if uopy supports it
                        pass

                uofile.write(recID, existing_record)
                conn.logger_info(f"END Writing file {FileName} rec {recID} with dict")
        except Exception as e:
            print(f"Error calling FileWrite {FileName}", str(e))
            raise HTTPException(status_code=418, detail=str(e.detail))

        return filerecords

    def _uogetfilewithselectlist(self, file_select : file_select_object):
        print(f"Call _uogetfilewithselectlist for : {str(file_select)})")
        filerecords = []
        try:
            filerecords = self._get_paged_records(file_select)
        except Exception as e:
            print(f"Error running command: {str(file_select)}", str(e))
            raise HTTPException(status_code=418, detail=str(e.detail))
        
        return filerecords

    
    def _get_paged_records(self, file_select: file_select_object):
        """
        Fetches a paginated list of records. 
        If a list_name is provided, it reads that list. 
        Otherwise, it executes the select_statement to create a new list.
        """
        # Extract parameters from the request object
        file_name = file_select.file_name
        dict_fields = file_select.dict_fields
        list_name = file_select.list_name
        current_page = file_select.page
        page_length = file_select.pagelen
        select_statement = file_select.select_criteria

        record_ids = []
        with self.pool.connection() as conn:
        # If a list name is provided, use it to read the list of record IDs
            if list_name:
                conn.logger_info(f"Reading from existing select list: {list_name}")
                get_list_cmd = f"GET-LIST {list_name}"
                command = uopy.Command(get_list_cmd, session=conn.socket)
                command.run()
                select_list = uopy.List(0, session=conn.socket)
                record_ids = select_list.read_list()               
        # If no list name but a statement is provided, execute the select statement
            elif select_statement:
                conn.logger_info(f"Executing select statement: {select_statement}")
                # Execute the command, which populates the default select list (0)
                command = uopy.Command(select_statement, session=conn.socket)
                command.run()
                select_list = uopy.List(0, session=conn.socket)
                record_ids = select_list.read_list() 
                #now save the list to server _PH_
                list_name = file_name + str(uuid4().hex)
                save_list_cmd = f"SAVE-LIST {list_name}"
                command = uopy.Command(save_list_cmd, session=conn.socket)
                command.run()
                
            else:
                # Fallback to selecting all records if no statement or list is provided
                conn.logger_info(f"No select statement or list provided. Selecting all from {file_name}")
                Exception("Either select_criteria or list_name must be provided.")

            records = []
            # Calculate pagination start and end indices
            start_index = (current_page - 1) * page_length
            end_index = start_index + page_length

            # Get the slice of IDs for the current page
            page_ids = record_ids[start_index:end_index]
            
            # Return early if no records are on this page
            if not page_ids:
                return {'select_list': list_name, 'records': records}

            # Open the file to read records
            uofile = uopy.File(file_name, None, session=conn.socket)

            # Read records for the IDs in the current page
            for record_id in page_ids:
                if record_id:
                    my_dict = self._read_record_with_dict(uofile, record_id, dict_fields, file_name)
                    records.append(my_dict)
            return {'select_list': list_name, 'records': records}


    def _uodeletefilebyid(self, FileName: str, recID: str):
        print("Call _uodeletefilebyid", FileName, recID)
        try:
            with self.pool.connection() as conn:
                conn.logger_info(f"BEGIN Deleting record {recID} from file {FileName}")
                uofile = uopy.File(FileName, None, session=conn.socket)
                uofile.delete(recID)
                conn.logger_info(f"END Deleting record {recID} from file {FileName}")
        except uopy.UopyError as e:
            if "RECORD NOT FOUND" in str(e).upper():
                raise HTTPException(status_code=404, detail=f"Record '{recID}' not found in file '{FileName}'")
            else:
                print(f"Error deleting record {recID} from file {FileName}", str(e))
                raise HTTPException(status_code=418, detail=str(e.detail))
        except Exception as e:
            print(f"Error deleting record {recID} from file {FileName}", str(e))
            raise HTTPException(status_code=418, detail=str(e.detail))
        return {"message": f"Record {recID} deleted successfully from file {FileName}"}

    def run(self):
        # uvicorn.run(self.app, host="0.0.0.0", port=8000) #work but i wanna use 
        # reload=True which nedd to pass app in pattern "module:app"
        uvicorn.run(self.app, host="0.0.0.0", port=8200, reload=True, use_colors=False) 
                 # self.app ->  server.app

server = UOFastServer()

if __name__ == "__main__":
    server.run()