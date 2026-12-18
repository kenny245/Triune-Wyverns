package wyverns;

import com.github.alexthe666.iceandfire.client.IafClientSetup;
import com.github.alexthe666.iceandfire.client.render.entity.RenderDragonSkull;
import com.github.alexthe666.iceandfire.entity.EntityDragonSkull;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Quaternion;
import com.mojang.math.Vector3f;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;

/** Placed skulls use the very same jaw and cranial fenestrae as skeletal dragons. */
final class TrophyRenderer extends RenderDragonSkull {
    TrophyRenderer(EntityRendererProvider.Context context) {
        super(context, IafClientSetup.FIRE_DRAGON_BASE_MODEL, IafClientSetup.ICE_DRAGON_BASE_MODEL,
              IafClientSetup.LIGHTNING_DRAGON_BASE_MODEL);
    }
    private static SkinModel skin(EntityDragonSkull skull) {
        int type=skull.getDragonType();
        return SkinRenderers.SKINS[type==1||type==2?type:0];
    }
    @Override public ResourceLocation getTextureLocation(EntityDragonSkull skull) {
        SkinModel skin=skin(skull);
        return skin==null?super.getTextureLocation(skull):skin.texture();
    }
    @Override public void render(EntityDragonSkull skull,float yaw,float tick,PoseStack stack,MultiBufferSource buffers,int light) {
        SkinModel skin=skin(skull);
        if(skin==null){super.render(skull,yaw,tick,stack,buffers,light);return;}
        stack.m_85836_();
        try {
            final boolean wall=skull.isOnWall();
            float size=getRenderSize(skull)/3f;
            stack.m_85845_(new Quaternion(Vector3f.f_122223_,-180,true));
            stack.m_85845_(new Quaternion(Vector3f.f_122224_,180-skull.getYaw(),true));
            stack.m_85841_(size,size,size);
            stack.m_85837_(0,wall?-.245:-.196,wall?.006:.285);
            if(wall)stack.m_85845_(new Quaternion(Vector3f.f_122223_,50,true));
            var out=buffers.m_6299_(RenderType.m_110458_(skin.texture()));
            skin.mesh.trophy(stack,out,light,OverlayTexture.f_118083_,skull.getDragonStage());
        } finally {stack.m_85849_();}
    }
}
