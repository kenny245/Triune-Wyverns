package wyverns;

import com.github.alexthe666.citadel.animation.Animation;
import com.github.alexthe666.citadel.animation.IAnimatedEntity;
import com.github.alexthe666.citadel.client.model.TabulaModel;
import com.github.alexthe666.iceandfire.client.model.animator.*;
import com.github.alexthe666.iceandfire.client.model.util.TabulaModelHandlerHelper;
import com.github.alexthe666.iceandfire.entity.EntityDragonBase;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;

import java.io.IOException;

/** The regular Tabula pose is left intact for passenger, item and banner attachments.
 * Only the draw call uses the new surface. No reference to the last world or entity is retained. */
final class SkinModel extends TabulaModel {
    private static final String[] ELEMENTS = {"fire", "ice", "lightning"};
    private static final EquipmentSlot[] SLOTS =
            {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};
    final String element;
    final SkinMesh mesh;
    private final ResourceLocation[] atlas = new ResourceLocation[4];
    private final int[] armor = new int[4];
    private int stage = 5, variant;
    private boolean eyes = true, male, bones, dead, mounted;
    private float folded, lifted, contact, sleeping, breath;

    SkinModel(int type) throws IOException {
        super(TabulaModelHandlerHelper.loadTabulaModel("/assets/iceandfire/models/tabula/" +
                        ELEMENTS[type]+"dragon/"+ELEMENTS[type]+"dragon_ground"),
                switch (type) {
                    case 0 -> new FireDragonTabulaModelAnimator();
                    case 1 -> new IceDragonTabulaModelAnimator();
                    default -> new LightningTabulaDragonAnimator();
                });
        element = ELEMENTS[type];
        // The block edition paints all four dyes directly. The sculpt edition pigments one
        // neutral microtexture per species in the vertex colors to keep texture memory low.
        boolean painted = SkinModel.class.getResource("/assets/triunewyverns/textures/entity/" + element + "_1.png") != null;
        for (int i = 0; i < atlas.length; i++) {
            String suffix = painted && i != 0 ? "_" + i : "";
            atlas[i] = ResourceLocation.m_135820_(TriuneWyverns.ID + ":textures/entity/" + element + suffix + ".png");
        }
        mesh = new SkinMesh(this, element);
    }

    ResourceLocation texture() { return atlas[0]; }
    ResourceLocation texture(int variant) { return atlas[variant>=0 && variant<4 ? variant : 0]; }

    private static float fade(float t) {
        float a = Math.max(0, Math.min(1, t));
        return a * a * (3 - 2 * a);
    }

    @Override public void m_6973_(Entity e, float limb, float amount, float time, float yaw, float pitch) {
        super.m_6973_(e, limb, amount, time, yaw, pitch);
        if (!(e instanceof EntityDragonBase d)) return;
        stage = d.getDragonStage();
        variant = d.getVariant() >= 0 && d.getVariant() < 4 ? d.getVariant() : 0;
        eyes = d.shouldRenderEyes();
        male = d.isMale();
        dead = d.isModelDead();
        // I&F's death-stage threshold rounds down to zero for hatchlings.
        bones = dead && d.isSkeletal();
        mounted = d.getRidingPlayer() != null;
        for (int i=0; i<SLOTS.length; i++) {
            armor[i] = Math.min(8, Math.max(0, d.getArmorOrdinal(d.m_6844_(SLOTS[i]))));
        }
        sleeping=fade(d.sleepProgress / 12);
        contact=dead ? 0 : 1-fade(Math.max(d.ridingProgress,Math.max(d.hoverProgress,
                Math.max(d.flyProgress, d.swimProgress))) / 5);
        // A folded-wing stance follows the original animation. Fade back to the native angles
        // before the air, water, sleep, seated, shoulder or attack poses take over.
        float special = Math.max(Math.max(d.sleepProgress, d.sitProgress), Math.max(d.ridingProgress, d.modelDeadProgress));
        special = Math.max(special, Math.max(d.hoverProgress, Math.max(d.flyProgress, d.swimProgress)));
        float finger = getCube("fingerL1.1").rotateAngleX;
        folded = dead ? 0 : (1 - fade(special / 10)) * fade((finger - 1.40f) / .64f);
        float gesture = 0;
        Animation animation = d.getAnimation();
        if (animation != null && animation != IAnimatedEntity.NO_ANIMATION) {
            int tick = d.getAnimationTick();
            gesture = fade(Math.min(tick, animation.getDuration()-tick) / 4f);
        }
        folded *= 1 - gesture;
        contact *= fade((finger-1.41f)/.6f) * (1-gesture);
        // A hint of reflected light in the mouth, exclusively during the native breath action.
        breath = (dead || d.m_5803_()) ? 0 : fade(d.fireBreathProgress / 8f);
        lifted = folded * (1 - fade(d.fireBreathProgress / 3f));
        if (mounted || d.isBreathingFire() || d.getAnimation() == EntityDragonBase.ANIMATION_SHAKEPREY) lifted = 0;
    }

    @Override public void m_7695_(PoseStack pose, VertexConsumer out, int light, int overlay,
                                 float red, float green, float blue, float alpha) {
        mesh.draw(pose, out, light, overlay, red, green, blue, alpha, stage, eyes, male, bones,
                armor, dead, folded, lifted, contact, sleeping, variant, false, mounted, breath);
    }
}
