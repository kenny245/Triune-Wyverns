package wyverns;

import com.github.alexthe666.citadel.client.model.TabulaModel;
import com.github.alexthe666.citadel.client.model.TabulaModelHandler;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexFormat;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.nio.ByteBuffer;

/** Run on a plain production classpath, one edition at a time. No GL context or world required. */
public final class MeshSmokeTest {
    private static final BufferBuilder BUFFER = new BufferBuilder(1 << 20);
    private static final VertexFormat ENTITY = DefaultVertexFormat.f_85812_;

    public static void main(String[] args) throws Exception {
        for (String kind : new String[]{"fire", "ice", "lightning"}) {
            String path = "/assets/iceandfire/models/tabula/" + kind + "dragon/" + kind + "dragon_ground";
            // On the plain JVM, resolve via Class.getResourceAsStream in Citadel.
            // I&F's helper expects Forge's class loader to handle a leading slash.
            var model = new TabulaModel(TabulaModelHandler.INSTANCE.loadTabulaModel(path));
            var mesh = new SkinMesh(model, kind);
            for (boolean skull : new boolean[]{false, true}) {
                PoseStack pose = new PoseStack();
                float[] local = draw(mesh, pose, skull);
                pose.m_85837_(1.5, -2.25, 3.75);
                pose.m_252781_(new Quaternionf().rotationXYZ(.4f, -.8f, .2f));
                pose.m_85841_(1.75f, 1.75f, 1.75f);
                Matrix4f expected = new Matrix4f(pose.m_85850_().m_252922_());
                float[] world = draw(mesh, pose, skull);
                if (world.length != local.length || !expected.equals(pose.m_85850_().m_252922_()))
                    throw new AssertionError("Changed topology or mutated the pose stack");
                var v = new Vector3f();
                for (int i = 0; i < local.length; i += 3) {
                    expected.transformPosition(v.set(local[i], local[i + 1], local[i + 2]));
                    if (!(v.distance(world[i], world[i + 1], world[i + 2]) < .0001f))
                        throw new AssertionError(kind + " vertex transform mismatch at " + i / 3);
                }
                System.out.printf("%s %s: %d joints, %d vertices OK%n", kind,
                        skull ? "skull" : "dragon", mesh.jointCount(), world.length / 3);
            }
        }
    }

    private static float[] draw(SkinMesh mesh, PoseStack pose, boolean skull) {
        BUFFER.m_166779_(VertexFormat.Mode.QUADS, ENTITY);
        if (skull) {
            mesh.trophy(pose, BUFFER, 0, 0, 5);
        } else {
            mesh.draw(pose, BUFFER, 0, 0, 1, 1, 1, 1, 5, true, true, false,
                    new int[]{1, 2, 3, 8}, false, 0, 0, 0, 0, 3, false, false, 0);
        }
        var batch = BUFFER.m_231175_();
        try {
            int count = batch.m_231198_().f_85734_();
            if (count == 0 || count % 4 != 0) throw new AssertionError("Expected complete quads");
            ByteBuffer data = batch.m_231196_();
            float[] xyz = new float[3 * count];
            for (int i = 0; i < count; i++) {
                int offset = i * ENTITY.m_86020_();
                for (int axis = 0; axis < 3; axis++)
                    xyz[3 * i + axis] = data.getFloat(offset + 4 * axis);
            }
            return xyz;
        } finally {
            batch.m_231200_();
        }
    }
}
