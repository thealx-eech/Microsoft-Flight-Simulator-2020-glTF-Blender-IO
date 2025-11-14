import bpy
import os
import sys
import json

# Add the addon to the path
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "addons"))


class TestDetailTextureBug:
    def setup_method(self, method):
        self.clean_up()

    def teardown_method(self, method):
        self.clean_up()

    def clean_up(self):
        # Delete all objects
        bpy.ops.object.select_all(action="SELECT")
        bpy.ops.object.delete()

        # Delete all materials
        for material in bpy.data.materials:
            bpy.data.materials.remove(material)

        # Delete all images
        for image in bpy.data.images:
            bpy.data.images.remove(image)

    def test_detail_texture_bug(self):
        # Create two materials
        material_a = bpy.data.materials.new("MaterialA")
        material_b = bpy.data.materials.new("MaterialB")

        # Create two images
        image_a = bpy.data.images.new("ImageA", 16, 16)
        image_b = bpy.data.images.new("ImageB", 16, 16)

        # Set the detail color textures
        material_a.msfs_detail_color_texture = image_a
        material_b.msfs_detail_color_texture = image_b

        # Create two objects
        bpy.ops.mesh.primitive_cube_add()
        object_a = bpy.context.object
        object_a.data.materials.append(material_a)

        bpy.ops.mesh.primitive_cube_add()
        object_b = bpy.context.object
        object_b.data.materials.append(material_b)

        # Export to glTF
        bpy.ops.export_scene.gltf(
            filepath="test.gltf",
            check_existing=False,
            export_format="GLTF_SEPARATE",
            export_apply=True,
        )

        # Read the glTF file
        with open("test.gltf", "r") as f:
            gltf = json.load(f)

        # Get the materials
        mat_a = next(
            (m for m in gltf["materials"] if m["name"] == "MaterialA"), None
        )
        mat_b = next(
            (m for m in gltf["materials"] if m["name"] == "MaterialB"), None
        )

        # Get the images
        img_a = next(
            (i for i, img in enumerate(gltf["images"]) if img["name"] == "ImageA"),
            None,
        )
        img_b = next(
            (i for i, img in enumerate(gltf["images"]) if img["name"] == "ImageB"),
            None,
        )

        # Get the detail color texture indices
        tex_a_index = mat_a["extensions"]["ASOBO_material_detail_map"][
            "detailColorTexture"
        ]["index"]
        tex_b_index = mat_b["extensions"]["ASOBO_material_detail_map"][
            "detailColorTexture"
        ]["index"]

        # Get the source image indices
        img_a_index = gltf["textures"][tex_a_index]["source"]
        img_b_index = gltf["textures"][tex_b_index]["source"]

        # Check that the detail textures are correct
        assert img_a_index == img_a
        assert img_b_index == img_b


if __name__ == "__main__":
    import pytest

    pytest.main([__file__])
