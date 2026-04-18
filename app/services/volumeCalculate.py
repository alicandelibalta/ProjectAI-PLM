import os
from OCC.Core.STEPControl import STEPControl_Reader
from OCC.Core.GProp import GProp_GProps
from OCC.Core.BRepGProp import brepgprop_VolumeProperties, brepgprop_SurfaceProperties
from OCC.Core.IFSelect import IFSelect_RetDone

class VolumeService:
    @staticmethod
    def process_step_file(file_path: str):
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Dosya bulunamadı: {file_path}")

        reader = STEPControl_Reader()
        status = reader.ReadFile(file_path)

        if status == IFSelect_RetDone:
            reader.TransferRoots()
            shape = reader.OneShape()

            # 1. Hacim Hesaplama
            vol_props = GProp_GProps()
            brepgprop_VolumeProperties(shape, vol_props)
            volume = vol_props.Mass()

            # 2. Yüzey Alanı Hesaplama
            surf_props = GProp_GProps()
            brepgprop_SurfaceProperties(shape, surf_props)
            surface_area = surf_props.Mass()

            return {
                "file_name": os.path.basename(file_path),
                "volume": round(volume, 4),
                "surface_area": round(surface_area, 4),
                "status": "Success"
            }
        
        return {"status": "Failure", "error": "Geçersiz format"}