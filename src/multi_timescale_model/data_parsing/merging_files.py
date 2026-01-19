from pyKES.database.database_experiments import ExperimentalDataset
import pprint as pp

def merging_251115():

    ExperimentalDataset.merge_hdf5_files(
        filenames = [
            'data/250814_liquid_phase_O2.h5',
            'data/250910_NMR_Kinetic_Data.h5'],
        output_filename = 'data/251113_Combined_O2_NMR_Data.h5'
    )

    dataset = ExperimentalDataset.load_from_hdf5('data/251113_Combined_O2_NMR_Data.h5')

    #print(dataset.overview_df)
    pp.pprint(dataset.experiments.keys())

def merging_251116():

    ExperimentalDataset.merge_hdf5_files(
        filenames = [
            'data/251116_liquid_phase_O2.h5',
            'data/251116_NMR_Kinetic_Data.h5'],
        output_filename = 'data/251116_Combined_O2_NMR_Data_uM.h5'
    )

    dataset = ExperimentalDataset.load_from_hdf5('data/251116_Combined_O2_NMR_Data_uM.h5')

    #print(dataset.overview_df)
    pp.pprint(dataset.experiments.keys())

def merging_260115():

    ExperimentalDataset.merge_hdf5_files(
        filenames = [
            'data/260115_liquid_phase_O2.h5',
            'data/260115_NMR_Kinetic_Data.h5'],
        output_filename = 'data/260115_Combined_O2_NMR_Data.h5'
    )

    dataset = ExperimentalDataset.load_from_hdf5('data/260115_Combined_O2_NMR_Data.h5')

    #print(dataset.overview_df)
    pp.pprint(dataset.experiments.keys())

if __name__ == '__main__':
    #merging_251115()
    #merging_251116()
    merging_260115()