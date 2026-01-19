import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import pprint as pp

from pyKES.database.data_processing import read_in_experiments_multiprocessing
from pyKES.database.database_experiments import ExperimentalDataset, Experiment
from pyKES.utilities.find_nearest import find_nearest
from pyKES.utilities.get_experiments import get_experiments_by_metadata, get_unique_metadata_values

from multi_timescale_model.data_parsing.general_parsing_functions import metadata_retrival_function_general

def metadata_retrival_function_O2(file_name, overview_df):
    """
    Extract metadata for a specific experiment and return as dictionary.
    
    Args:
        file_name: string matching value in 'name' column
        overview_df: pandas DataFrame with experiment metadata
        
    Returns:
        dict: Key-value pairs for all columns of the matching experiment
    """

    metadata_dict = metadata_retrival_function_general(file_name, overview_df)
    metadata_dict['photon_flux'] = metadata_dict['power'] * 1.32E+18 # Taken from EES 2021, based on actinometry
    metadata_dict['concentration [uM]'] = metadata_dict['concentration [M]'] * 1E+6
    metadata_dict['concentration [mM]'] = metadata_dict['concentration [M]'] * 1E+3

    return metadata_dict

def raw_data_reading_function_O2(file_name, metadata_dict): 
    '''
    '''
     
    sensors = metadata_dict['sensors']
    channel = metadata_dict['channel']     

    raw_data = np.genfromtxt(file_name, 
                             skip_header=14+(2*sensors-2), 
                             encoding='ISO8859', 
                             usecols = (0,1,2,3,4,5,6,7,8,9,10,11))
    
    raw_data_dict = {
        'time': raw_data[:,2],
        'O2_concentration': raw_data[:,2+channel],
        'temperature': raw_data[:,6+channel]
    }

    return raw_data_dict

def processing_function_O2(raw_data_dict, metadata_dict):
    """
    Process raw O2 concentration data by extracting features and normalizing.
    
    This function performs the following operations:
    1. Calculates time ranges for data extraction based on metadata offsets
    2. Extracts pre-feature baseline O2 concentration for background correction
    3. Extracts feature data within the specified time window
    4. Applies baseline correction by subtracting pre-feature average
    5. Normalizes O2 concentration based on starting material concentration

    Parameters
    ----------
    raw_data_dict : dict
        Dictionary containing raw experimental data with keys:
        
        - 'time' : np.array
            Time values in seconds
        - 'O2_concentration' : np.array
            O2 concentration values in μM
        - 'temperature' : np.array
            Temperature values (not used in processing)
            
    metadata_dict : dict
        Dictionary containing experiment metadata with keys:
        
        - 'offset' : float
            Base time offset in seconds
        - 'offset_correction' : float
            Additional offset correction in seconds
        - 'start' : float
            Start time for pre-feature baseline in seconds
        - 'feature_end' : float
            Duration of feature window in seconds
        - 'concentration [M]' : float
            Starting material concentration in M

    Returns
    -------
    dict
        Processed data dictionary with keys:
        
        - 'time_s' : np.array
            Feature time values relative to offset-corrected start (s)
        - 'O2_concentration_uM' : np.array
            Baseline-corrected O2 concentration (μM)
        - 'O2_concentration_normalized' : np.array
            O2 concentration normalized by starting material concentration (μM/M)

    Notes
    -----
    - Pre-feature baseline is calculated as average O2 concentration from 'start' 
      to 'offset + offset_correction'
    - Feature data is extracted from 'offset + offset_correction' to 
      'offset + offset_correction + feature_end'
    - Normalization converts O2 concentration from uM to fraction of starting material
    - All time values in output are relative to the offset-corrected start time
    """

    # Select relevant data ranges based on metdata 
    offset_corrected = metadata_dict['offset'] + metadata_dict['offset_correction']
    start = metadata_dict['start']
    end = offset_corrected + metadata_dict['feature_end']

    idx = find_nearest(raw_data_dict['time'], 
                       (start, offset_corrected, end))
    
    pre_feature_average_O2 = np.average(
        raw_data_dict['O2_concentration'][idx[0]:idx[1]]
        )
    
    feature_time = raw_data_dict['time'][idx[1]+1:idx[2]] - offset_corrected
    feature_O2 = raw_data_dict['O2_concentration'][idx[1]+1:idx[2]] - pre_feature_average_O2 # units of uM

    # Normalize O2 amount based on concentration of starting material
    O2_normalized = feature_O2 / metadata_dict['concentration [uM]'] 

    # Convert to other concentration units
    feature_O2_mM = feature_O2 / 1E+3  # uM to mM
    feature_O2_M = feature_O2 / 1E+6    # uM to M

    # Storing data processed data dict
    processed_data_dict = {
        'time_s': feature_time,
        '[A-mono]_M_initial': metadata_dict['concentration [M]'],
        '[A-mono]_mM_initial': metadata_dict['concentration [mM]'],
        '[A-mono]_uM_initial': metadata_dict['concentration [uM]'],
        'O2_concentration_M': feature_O2_M,
        'O2_concentration_mM': feature_O2_mM,
        'O2_concentration_uM': feature_O2,
        'O2_concentration_normalized': O2_normalized,
    }

    return processed_data_dict

def post_processing_function_O2(dataset):
    '''
    Average reproductions
    '''

    # Get all active intensity experiments
    intensity_group = get_experiments_by_metadata(
                                dataset.experiments, 
                                type = 'intensity',
                                active = 'True')
    # Get unique powers            
    powers = get_unique_metadata_values(
                    intensity_group, 
                    'power')
    
    # Average data for each power and create average experiments
    for power in powers:
        O2_data = []
        names_underlying_experiments = []

        # Get all reproductions for this power
        reproductions = get_experiments_by_metadata(
                                        intensity_group, 
                                        power = power)

        # Collect O2 concentration data from each reproduction
        for name, experiment in reproductions.items():
            O2_data.append(experiment.processed_data['O2_concentration_normalized'])
            names_underlying_experiments.append(name)

        # Calculate mean O2 concentration across all reproductions
        O2_data_array = np.stack(O2_data, axis = 0)
        O2_data_mean = np.mean(O2_data_array, axis=0)
        
        # Create average experiment
        average_experiment = Experiment(
            experiment_name = f"{power}_average",
            group = 'O2_intensity_averages',
            raw_data_file = 'None',  # No raw data file for average
            color = experiment.color,
            metadata = {
                'experiment_name': f"{power}_average",
                'underlying_experiments': ', '.join(names_underlying_experiments),
                'average': 'True',
                'active': 'True',
                'type': 'intensity',
                'power': power,
                'photon_flux': experiment.metadata['photon_flux'],
                'concentration [M]': experiment.metadata['concentration [M]'],
                'concentration [mM]': experiment.metadata['concentration [mM]'],
                'concentration [uM]': experiment.metadata['concentration [uM]'],
            },
            raw_data = {},
            processed_data = {
                'time_s': experiment.processed_data['time_s'],
                'O2_concentration_normalized': O2_data_mean,
                '[A-mono]_M_initial': experiment.metadata['concentration [M]'],
                '[A-mono]_mM_initial': experiment.metadata['concentration [mM]'],
                '[A-mono]_uM_initial': experiment.metadata['concentration [uM]'],
                'O2_concentration_M': O2_data_mean * experiment.metadata['concentration [M]'],
                'O2_concentration_mM': O2_data_mean * experiment.metadata['concentration [mM]'],
                'O2_concentration_uM': O2_data_mean * experiment.metadata['concentration [uM]'],
            }
        )   

        # Add average experiment to dataset
        dataset.add_experiment(average_experiment)


def generate_dataset():
    """
    Generate a complete O2 experimental dataset from Excel metadata and raw data files.
    
    This function creates a hierarchical dataset structure containing liquid phase O2 
    evolution experiments. The dataset is built by reading metadata from an Excel file,
    processing matching raw data files, and organizing everything into a structured format.
    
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
            │   └── Path to the original .txt data file
            ├── color : str
            │   └── Plot color assigned to this experiment
            ├── metadata : Dict[str, any]
            │   ├── 'active' : str ('TRUE'/'FALSE')
            │   ├── 'type' : str ('intensity', 'concentration', etc.)
            │   ├── 'offset' : float (time offset in seconds)
            │   ├── 'offset_correction' : float (additional offset correction)
            │   ├── 'start' : float (baseline start time)
            │   ├── 'feature_end' : float (feature duration)
            │   ├── 'concentration [M]' : float (starting material concentration)
            │   ├── 'sensors' : int (number of sensors in data file)
            │   ├── 'channel' : int (data channel to extract)
            │   └── ... (other experiment-specific parameters)
            ├── raw_data : Dict[str, np.array]
            │   ├── 'time' : np.array (time values in seconds)
            │   ├── 'O2_concentration' : np.array (raw O2 concentration in μM)
            │   └── 'temperature' : np.array (temperature values)
            └── processed_data : Dict[str, np.array]
                ├── 'time_s' : np.array (feature time relative to offset)
                ├── 'O2_concentration_uM' : np.array (baseline-corrected O2 in μM)
                └── 'O2_concentration_normalized' : np.array (normalized by starting material)
    
    Processing Pipeline
    -------------------
    1. Read experiment metadata from Excel file with 'active' column as strings
    2. Create ExperimentalDataset with overview DataFrame
    3. Search for raw data files matching keywords ['JS'] in specified directory
    4. For each matching file:
       - Extract metadata using metadata_retrival_function_O2
       - Read raw data using raw_data_reading_function_O2  
       - Process data using processing_function_O2
       - Create Experiment object with all data and metadata
    5. Save complete dataset to HDF5 file for future loading
    
    Output File
    -----------
    Saves dataset to 'data/250814_liquid_phase_O2.h5' containing:
    - All experiment objects with raw and processed data
    - Metadata for filtering and analysis
    - Overview DataFrame for quick experiment lookup
    
    Notes
    -----
    - Only processes files containing 'JS' in filename
    - Preserves 'TRUE'/'FALSE' strings in 'active' column for filtering
    - Each experiment gets unique color assignment for plotting
    - Raw data files must follow expected format (14+ header lines, specific columns)
    """

    overview_df = pd.read_excel(
        'data/Liquid_Phase_O2_Data/Liquid_Phase_O2_Experiments_Metadata.xlsx',
        sheet_name='Sheet1',
        dtype={'active': str}  # Force 'active' column to be read as strings
    )

    dataset = ExperimentalDataset(overview_df = overview_df)
    
    keywords = ['JS']
    directory = 'data/Liquid_Phase_O2_Data'

    # Read in experiments
    results = read_in_experiments_multiprocessing(
        dataset,
        metadata_retrival_function_O2,
        raw_data_reading_function_O2,
        processing_function_O2,
        keywords = keywords,
        directory = directory
    )

    # Adding post-processing step to average reproductions
    post_processing_function_O2(dataset)

    # Save the dataset to HDF5 for future use
    dataset.save_to_hdf5('data/260115_liquid_phase_O2.h5')

def main():

    loaded_dataset = ExperimentalDataset.load_from_hdf5('data/260115_liquid_phase_O2.h5')

    average_experiments = get_experiments_by_metadata(
        loaded_dataset.experiments, 
        average = 'True',
        active = 'True'
    )

    for name, experiment in average_experiments.items():

        plt.plot(
            experiment.processed_data['time_s'], 
            experiment.processed_data['O2_concentration_uM'], 
            '.',
            color = experiment.color,
            label = experiment.metadata['experiment_name']
        )
  
    plt.show()



if __name__ == '__main__':
    generate_dataset()
    #main()