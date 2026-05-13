import os
from typing import Union
from logging import Logger

import boto3
from tqdm import tqdm
from glob import glob
from botocore.exceptions import NoCredentialsError

class S3Interaction(object):
    def __init__(self, bucket: str, logger:Logger=None):
        self.bucket = bucket    
        self.logger = logger
        self.s3 = boto3.client('s3')
    
    def delete_dir(self, path: str) -> None:
        objects = self.s3.list_objects(Bucket=self.bucket, Prefix=path)
        for obj in tqdm(objects['Contents'], desc="Deleing File: "):
            # dele
            self.s3.delete_object(Bucket=self.bucket, Key=obj['Key'])
        
        # delete empty dir  
        self.s3.delete_object(Bucket=self.bucket, Key=path)
    
    def list_uploaded_videos(self, path: str, is_dir: bool = False) -> list:
        if is_dir:
            content = self.s3.list_objects(Bucket=self.bucket, Prefix=path, Delimiter="/").get('CommonPrefixes')
            return [el.get('Prefix') for el in content]
        else:
            content = self.s3.list_objects(Bucket=self.bucket, Prefix=path)['Contents']
            return [el['Key'] for el in content]
    def list_files(self, path:str )-> list:
        res = self.s3.list_objects_v2(Bucket =self.bucket ,Prefix = path)
        print(res)
    
    
    def move_files_between_directories(self, source_directory, destination_directory):
        objects = self.s3.list_objects(Bucket=self.bucket, Prefix=source_directory)
        
        if "Contents" in objects:
            for obj in tqdm(objects['Contents'], desc=f"Moving Files"):
                # Construct the source and destination keys
                source_key = obj['Key']
                destination_key = source_key.replace(source_directory, destination_directory, 1)

                # Copy the object to the new destination
                self.s3.copy_object(
                    Bucket=self.bucket,
                    CopySource={'Bucket': self.bucket, 'Key': source_key},
                    Key=destination_key
                )

                # Delete the original object from the source directory
                self.s3.delete_object(Bucket=self.bucket, Key=source_key)
                
                if self.logger:
                    self.logger.info(f"Moved: {source_key} to {destination_key}")
    
    
    def download_and_save_file(self, obj_path, save_path):
        self.s3.download_file(self.bucket, obj_path, save_path)
        return 
        
    def upload(self, local_file, s3_file, deleteAfterUpload: bool = False):
        try:
            if not os.path.isdir(local_file):
                try:
                    self.s3.head_object(Bucket=self.bucket, Key=s3_file)
                    
                    if self.logger:
                        self.logger.info(f"Path found on S3! Skipping {s3_file}...")
                except:
                    
                    self.s3.upload_file(local_file, self.bucket, s3_file)
                    
                    # confirm if logs got uploaded
                    try:
                        
                        self.s3.head_object(Bucket=self.bucket, Key=s3_file)
                        
                        if self.logger:
                            self.logger.info(f"{local_file} Uploaded to {s3_file}")
                        
                        if deleteAfterUpload:
                            os.remove(local_file)
                    
                    except Exception as e:
                        if self.logger:
                            self.logger.error(f"FAILED to upload {local_file} {e}")
            else:
                
                for fileV in glob(local_file + "/*"):
                    x = self.upload(fileV, os.path.join(s3_file, f"{fileV.split('/')[-1]}"), deleteAfterUpload)
                    if not x:
                        return False
                
                    if deleteAfterUpload and os.path.isdir(fileV):
                        try:
                            os.removedirs(fileV)
                        except Exception as e:
                            if self.logger:
                                self.logger.error(e)
                
            return True
        
        except NoCredentialsError:
            if self.logger:
                self.logger.error("Credentials not available")
            return False
        
        except FileNotFoundError:
            if self.logger:
                self.logger.error("The file was not found", local_file)
            return False
        
        except Exception as e:
            if self.logger:
                self.logger.error(e)
            return False
    
    def upload_to_s3(self,bucket_name, folder_prefix, local_directory_path, file_name):
        local_file_path = local_directory_path+file_name
        with open(local_directory_path+file_name, 'rb') as file_obj:
            try:
                self.s3.upload_fileobj(
                    file_obj,
                    bucket_name,
                    folder_prefix+file_name,
                    
                )
                print(f"File {file_name} uploaded to s3://{bucket_name}/{folder_prefix}{file_name}")
            except FileNotFoundError:
                print(f"The file {local_file_path} was not found")
            except NoCredentialsError:
                print("Credentials not available")
            except Exception as e:
                print(f"An error occurred: {e}")
        
    def download_session(self, s3_base: str, save_path: str, session_id: str):
        try:
            session = self.list_uploaded_videos(path=os.path.join(s3_base, session_id), is_dir=True)
            
            video_path = os.path.join(save_path, session_id)
            
            if session is None:
                if self.logger:
                    self.logger.warning(f"{session_id} not found")
                return
            
            if not os.path.exists(video_path):
                os.makedirs(video_path)
            
            for s in session:
                vids = self.list_uploaded_videos(path=s, is_dir=False)
                for vid in vids:
                    self.download_and_save_video(vid, os.path.join(video_path, vid.split('/')[-1]))
                
                # print(f"File Saved at {video_path}")
        except TypeError:
            if self.logger:
                self.logger.error(f"{session_id} not found")
        except Exception as e:
            raise e

 
