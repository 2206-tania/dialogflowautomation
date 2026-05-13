import boto3
import os
 
s3 = boto3.client('s3')
BUCKET = 'shl-interviewer-static'
module_id = "119452"
avatarName ="Alex"
company_id = "2831"
S3_PATH = f"shlInterviewer/{module_id}/{company_id}/assets/videos/{avatarName}/480/"

def list_files_in_directory(directory):
    try:
        # List all files and directories in the specified directory
        entries = os.listdir(directory)
       
        # Filter out directories, keep only files
        files = [f for f in entries if os.path.isfile(os.path.join(directory, f))]
       
        return files
    except FileNotFoundError:
        print(f"The directory {directory} does not exist.")
        return []
    except PermissionError:
        print(f"Permission denied to access {directory}.")
        return []
 
def list_objects_in_folder(bucket_name, folder_prefix):
    response = s3.list_objects_v2(Bucket=bucket_name, Prefix=folder_prefix, Delimiter='/')
    if 'Contents' in response:
        for obj in response['Contents']:
            key = obj['Key']
            size = obj['Size']
           
            # Fetch metadata
            metadata_response = s3.head_object(Bucket=bucket_name, Key=key)
            content_type = metadata_response.get('ContentType', 'Unknown')
            content_disposition = metadata_response.get('ContentDisposition', 'Unknown')
 
            print(f"File: {key}, Size: {size} bytes, ContentType: {content_type}, ContentDisposition: {content_disposition}")
    else:
        print("No files found.")
 
def upload_to_s3(bucket_name, folder_prefix, local_directory_path, file_name):
    with open(local_directory_path+file_name, 'rb') as file_obj:
        try:
            s3.upload_fileobj(
                file_obj,
                bucket_name,
                folder_prefix+file_name,
                # ExtraArgs={
                #     'ContentType': 'application/pdf'
                # }
            )
            print(f"File {file_name} uploaded to s3://{bucket_name}/{folder_prefix}{file_name}")
        except FileNotFoundError:
            print(f"The file {local_directory_path+file_name} was not found")
        except NoCredentialsError:
            print("Credentials not available")
        except Exception as e:
            print(f"An error occurred: {e}")
 

def download_from_s3(bucket_name, file_key, download_path):
    """
    Downloads a file from an S3 bucket.
    
    :param bucket_name: Name of the S3 bucket
    :param file_key: Key (path) of the file in the S3 bucket
    :param download_path: Local path where the file will be saved
    """
    try:
        s3 = boto3.client('s3')
        s3.download_file(bucket_name, file_key, download_path)
        print(f"File {file_key} downloaded to {download_path}")
    except FileNotFoundError:
        print(f"The local directory {download_path} does not exist.")
    except NoCredentialsError:
        print("Credentials not available.")
    except Exception as e:
        print(f"An error occurred: {e}")

# Example usage:
# download_from_s3('my-bucket', 'path/to/myfile.txt', '/local/path/myfile.txt')


# check bucket
def show_data_inside_bucket(bucket_name):
    response = s3.list_buckets()
    for bucket in response['Buckets']:
        if(bucket['Name'] == bucket_name):
            print(bucket)
 
# delete_file_from_s3(BUCKET, f"shlInterviewer/synergy/software_bug/{file}")
def delete_file_from_s3(bucket_name, s3_file_key):
    s3_client = boto3.client('s3')
 
    try:
        response = s3_client.delete_object(
            Bucket=bucket_name,
            Key=s3_file_key
        )
        print(f"File {s3_file_key} deleted from bucket {bucket_name}")
        return response
    except ClientError as e:
        print(f"Client error occurred: {e}")
    except NoCredentialsError:
        print("Credentials not available")      
 
if __name__ == '__main__':    
    directory_path =  "/home/vikash/dialogflow/DialogFlow_DB/SHL Generic Agent/Landscape/Videos_480/"
    dict = {'1_candidateName_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '2_referralName_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '3_candidateCity_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '3_candidateHobbies_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '4_candidateQualification_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '4_higherEducation_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '5_previousOrganization_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '5_previousTenure_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '5_reasonForLeaving_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '5_previousSalary_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '5_candidateDocuments_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '6_freeSpeechQuestion_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '7_rolePreference_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '7_rotationalShift_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '7_willingToRelocate_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '7_officePresence_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '7_salaryExpectation_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '7_joiningDate_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}, '8_candidateQnA_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my response.'}, '2_employeeID_If_ask_to_repeat_filler': {'dialogue': ' Let me repeat my question.'}}
    for file in dict:
        file += ".mp4"
        print(file)
        print(directory_path)
        upload_to_s3(BUCKET, S3_PATH, directory_path, file)
