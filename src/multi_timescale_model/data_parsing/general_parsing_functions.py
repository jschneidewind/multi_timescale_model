def metadata_retrival_function_general(file_name, overview_df):
    """
    Extract metadata for a specific experiment and return as dictionary.
    
    Args:
        file_name: string matching value in 'name' column
        overview_df: pandas DataFrame with experiment metadata
        
    Returns:
        dict: Key-value pairs for all columns of the matching experiment
    """

    file_name_without_path = file_name.split('/')[-1]

    experiment_row = overview_df[overview_df['name'] == file_name_without_path]
    
    if experiment_row.empty:
        raise ValueError(f"No experiment found with name: {file_name_without_path}")
    
    if len(experiment_row) > 1:
        raise ValueError(f"Multiple experiments found with name: {file_name_without_path}")
    
    metadata_dict = experiment_row.iloc[0].to_dict()
    metadata_dict['experiment_name'] = metadata_dict['experiment']

    return metadata_dict