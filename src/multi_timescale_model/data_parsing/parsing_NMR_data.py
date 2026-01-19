import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import pprint as pp
import ast

from pyKES.database.data_processing import read_in_experiments_multiprocessing
from pyKES.database.database_experiments import ExperimentalDataset, Experiment

from multi_timescale_model.data_parsing.general_parsing_functions import metadata_retrival_function_general

def metadata_retrival_function_NMR(file_name, overview_df):
    """
    Extract metadata for a specific experiment and return as dictionary.
    
    Args:
        file_name: string matching value in 'name' column
        overview_df: pandas DataFrame with experiment metadata
        
    Returns:
        dict: Key-value pairs for all columns of the matching experiment
    """

    metadata_dict = metadata_retrival_function_general(file_name, overview_df)
    metadata_dict['photon_flux'] = metadata_dict['power'] * 1.32E+18 
    # Taken from EES 2021, based on actinometry, not correct for kinetic NMR data since QTH light source was used,
    # while actionmetry factor is 320 - 500 nm Lumatec.

    metadata_dict['concentration [uM]'] = metadata_dict['concentration [M]'] * 1E+6
    metadata_dict['concentration [mM]'] = metadata_dict['concentration [M]'] * 1E+3
 
    return metadata_dict

def raw_data_reading_function_NMR(file_name, metadata_dict): 
    '''
    '''
     
    raw_data = pd.read_excel(
        file_name,
        sheet_name='Sheet1',
    )

    raw_data_dict = raw_data.to_dict('list')

    return raw_data_dict

def processing_function_NMR(raw_data_dict, metadata_dict):
    """

    """

    time_h = np.asarray(raw_data_dict['t / h'][:-1]) # leaving out last datapoint
    time_s = time_h * 3600

    columns_of_interest = ast.literal_eval(metadata_dict['Columns of interest'])

    nmr_data = []
    idx_mapping = {}

    for counter, column in enumerate(columns_of_interest):
        data_column = raw_data_dict[column][:-1] # leaving out last datapoint
        nmr_data.append(data_column)
        idx_mapping[counter] = columns_of_interest[column]
    
    nmr_data = np.asarray(nmr_data).T
    nmr_data_normalized = nmr_data / nmr_data.sum(axis = 1, keepdims=True)

    concentration_M = metadata_dict['concentration [M]']
    concentration_mM = concentration_M * 1E+3
    concentration_uM = concentration_M * 1E+6

    nmr_data_M = nmr_data_normalized * concentration_M
    nmr_data_mM = nmr_data_normalized * concentration_mM
    nmr_data_uM = nmr_data_normalized * concentration_uM

    processed_data_dict = {
        'time_s': time_s,
        'time_h': time_h,
    }

    for idx, compound in idx_mapping.items():
         processed_data_dict[f'{compound}_normalized'] = nmr_data_normalized[:, idx]
         processed_data_dict[f'{compound}_normalized_initial'] = nmr_data_normalized[0, idx]

         processed_data_dict[f'{compound}_M'] = nmr_data_M[:, idx]
         processed_data_dict[f'{compound}_M_initial'] = nmr_data_M[0, idx]

         processed_data_dict[f'{compound}_mM'] = nmr_data_mM[:, idx]
         processed_data_dict[f'{compound}_mM_initial'] = nmr_data_mM[0, idx]

         processed_data_dict[f'{compound}_uM'] = nmr_data_uM[:, idx]
         processed_data_dict[f'{compound}_uM_initial'] = nmr_data_uM[0, idx]

    return processed_data_dict

def generate_dataset():
    """
    Generate a complete NMR kinetic experimental dataset from Excel metadata and raw data files.
    
    This function creates a hierarchical dataset structure containing NMR kinetic 
    experiments tracking molecular transformations over time. The dataset is built by 
    reading metadata from an Excel file, processing matching raw data files, and 
    organizing everything into a structured format.
    
    Dataset Structure
    -----------------
    ExperimentalDataset
    ├── overview_df : pd.DataFrame
    │   └── Contains metadata for all experiments (from Excel file)
    └── experiments : Dict[str, Experiment]
        └── {experiment_name} : Experiment
            ├── experiment_name : str
            │   └── Unique identifier for the experiment
            ├── raw_data_file : str  
            │   └── Path to the original .xlsx data file
            ├── color : str
            │   └── Plot color assigned to this experiment
            ├── metadata : Dict[str, any]
            │   ├── 'active' : str ('TRUE'/'FALSE')
            │   ├── 'type' : str (experiment type identifier)
            │   ├── 'power' : float (light power in specified units)
            │   ├── 'photon_flux' : float (calculated photon flux, power * 1.32E+18)
            │   ├── 'Columns of interest' : str (JSON string mapping ppm columns to compounds)
            │   │   └── e.g., '{"104,3 ppm": "[F-cis]", "95,1 ppm": "[A-trans]", "88,2 ppm": "[A-mono]"}'
            │   └── ... (other experiment-specific parameters)
            ├── raw_data : Dict[str, list]
            │   ├── 't / h' : list (time values in hours)
            │   ├── '{ppm} ppm' : list (NMR integration values for each chemical shift)
            │   └── ... (additional ppm columns as specified in metadata)
            └── processed_data : Dict[str, np.array]
                ├── 'time_s' : np.array (time values in seconds)
                ├── 'time_h' : np.array (time values in hours)
                ├── '[F-cis]_normalized' : np.array (normalized F-cis concentration)
                ├── '[A-trans]_normalized' : np.array (normalized A-trans concentration)
                ├── '[A-mono]_normalized' : np.array (normalized A-mono concentration)
                └── ... (additional compounds as specified in 'Columns of interest')
    
    Processing Pipeline
    -------------------
    1. Read experiment metadata from Excel file with 'active' column as strings
    2. Create ExperimentalDataset with overview DataFrame
    3. Search for raw data files matching keywords ['JS'] in specified directory
    4. For each matching file:
       - Extract metadata using metadata_retrival_function_NMR (includes photon flux calculation)
       - Read raw NMR data using raw_data_reading_function_NMR (Excel to dict conversion)
       - Process data using processing_function_NMR (normalization of compound concentrations)
       - Create Experiment object with all data and metadata
    5. Save complete dataset to HDF5 file for future loading
    
    Output File
    -----------
    Saves dataset to 'data/250910_NMR_Kinetic_Data.h5' containing:
    - All experiment objects with raw and processed NMR data
    - Normalized concentration time series for each compound
    - Metadata including photon flux calculations and compound mappings
    - Overview DataFrame for quick experiment lookup
    
    Notes
    -----
    - Only processes files containing 'JS' in filename
    - Preserves 'TRUE'/'FALSE' strings in 'active' column for filtering
    - Each experiment gets unique color assignment for plotting
    - NMR data is normalized so compound concentrations sum to 1 at each time point
    - 'Columns of interest' metadata maps NMR chemical shifts to molecular species
    - Raw data files must be Excel format with 't / h' column and ppm columns
    - Last data point is excluded from processing (potentially incomplete measurement)
    """

    overview_df = pd.read_excel(
        'data/NMR_Kinetic_Data/NMR_kinetic_metadata.xlsx',
        sheet_name='Sheet1',
        dtype={'active': str}  # Force 'active' column to be read as strings
    )
    
    dataset = ExperimentalDataset(overview_df = overview_df)
    
    keywords = ['JS']
    directory = 'data/NMR_Kinetic_Data'

    # Read in experiments
    results = read_in_experiments_multiprocessing(
        dataset,
        metadata_retrival_function_NMR,
        raw_data_reading_function_NMR,
        processing_function_NMR,
        keywords = keywords,
        directory = directory
    )

    # Save the dataset to HDF5 for future use
    dataset.save_to_hdf5('data/260115_NMR_Kinetic_Data.h5')


def main():

    loaded_dataset = ExperimentalDataset.load_from_hdf5('data/260115_NMR_Kinetic_Data.h5')
    data = loaded_dataset.experiments['js_594']

    pp.pprint(data.processed_data)

    plt.plot(data.processed_data['time_h'], data.processed_data['[F-cis]_M'], 'o-', label='[F-cis]')
    plt.plot(data.processed_data['time_h'], data.processed_data['[A-trans]_M'], 'o-', label = '[A-trans]')
    plt.plot(data.processed_data['time_h'], data.processed_data['[A-mono]_M'], 'o-', label = '[A-mono]')
    plt.show()

if __name__ == '__main__':
    #generate_dataset()
    main()

