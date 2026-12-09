# Figures: sex-specific maps (Figure 1) and SIR scatter + coefficient plot (Figure 2).
# Run from the project root after the kit has finished (reads results in 결과/ = results, 요약/ = summary).
suppressMessages({library(sf);library(ggplot2);library(patchwork)})
s<-st_read(Sys.getenv("ST_SHP","data/boundary/final.shp"),quiet=TRUE); s$sigungu_cd<-as.integer(s$sigungu_cd)
am<-read.csv("area_map_229.csv",fileEncoding="UTF-8-BOM")
sir<-read.csv("data/derived/descriptive/district_SIR_2019_2024.csv",fileEncoding="UTF-8-BOM"); sir<-merge(sir,am[,c("sigungu_cd","area")],by="sigungu_cd")
OUT<-"figures"; dir.create(OUT,showWarnings=FALSE)
rm_<-readRDS("결과/S_male/model.rds")$summary.random$area[1:229,]; rf_<-readRDS("결과/S_female/model.rds")$summary.random$area[1:229,]
sir$RR_m<-exp(rm_$mean[sir$area]); sir$RR_f<-exp(rf_$mean[sir$area])
d<-merge(s,sir,by="sigungu_cd"); stopifnot(nrow(d)==229)
write.csv(st_drop_geometry(d)[,c("sigungu_cd","key","SIR_m","SIR_f","RR_m","RR_f")],file.path(OUT,"map_values.csv"),row.names=FALSE)
lim<-range(c(d$SIR_m,d$SIR_f)); lim2<-range(c(d$RR_m,d$RR_f))
th<-theme_void(base_size=11)+theme(plot.tag=element_text(size=22,face="bold"),legend.position="right")
bb<-st_bbox(s); ax<-bb[["xmax"]]-0.06*(bb[["xmax"]]-bb[["xmin"]]); h<-bb[["ymax"]]-bb[["ymin"]]
na<-function(p) p+annotate("segment",x=ax,xend=ax,y=bb[["ymax"]]-0.16*h,yend=bb[["ymax"]]-0.04*h,arrow=arrow(length=unit(.45,"cm")),linewidth=1.4)+annotate("text",x=ax,y=bb[["ymax"]]-0.20*h,label="N",size=9,fontface="bold")+coord_sf(expand=FALSE)
mp<-function(v,ttl,l,lab) na(ggplot(d)+geom_sf(aes(fill=.data[[v]]),colour="grey40",linewidth=.08)+scale_fill_distiller(palette="RdBu",limits=l,name=lab,direction=-1)+ggtitle(ttl)+th)
p<-(mp("SIR_m","Men, observed/expected",lim,"SIR")|mp("SIR_f","Women, observed/expected",lim,"SIR"))/(mp("RR_m","Men, smoothed spatial effect",lim2,"Relative\nrisk")|mp("RR_f","Women, smoothed spatial effect",lim2,"Relative\nrisk"))+plot_annotation(tag_levels="A")
ggsave(file.path(OUT,"Figure1_maps.png"),p,width=11,height=11,dpi=300,bg="white")
sc<-ggplot(st_drop_geometry(d),aes(SIR_m,SIR_f))+geom_abline(linetype=2,colour="grey50")+geom_point(colour="#1E00A7",alpha=.7)+labs(x="Men, SIR (2019-2024)",y="Women, SIR (2019-2024)")+theme_bw(base_size=12)+coord_equal()
cf<-read.csv("요약/모형별_계수.csv",fileEncoding="UTF-8-BOM"); cf<-cf[cf$id %in% c("M01_main","S_male","S_female"),]
cf$Model<-factor(c(M01_main="Both sexes",S_male="Men",S_female="Women")[cf$id],levels=c("Both sexes","Men","Women"))
nm<-c(z_university_graduate_share="University graduates",z_general_recipient_rate="Public assistance recipients",z_high_risk_drinking="High-risk drinking",z_smoking_rate="Smoking",z_walking_rate="Walking",z_moderate_pa_rate="Moderate physical activity",z_public_sport_fac_per100k="Public sports facilities",z_village_sport_fac_per100k="Village sports facilities",z_screening_uptake="Screening uptake",z_urban_population_share="Urban population",z_physicians_per_1000="Physicians",z_sex_ratio="Sex ratio",z_fiscal_autonomy="Fiscal autonomy",z_pop80_share="Aged 80+")
cf$Var<-factor(nm[cf$variable],levels=rev(nm))
fp<-ggplot(cf,aes(irr,Var,colour=Model))+geom_vline(xintercept=1,linetype=2)+geom_pointrange(aes(xmin=irr_lo,xmax=irr_hi),position=position_dodge(width=.6),size=.3)+scale_colour_manual(values=c("black","#1E00A7","#C8102E"))+labs(x="Rate ratio per 1 SD (95% credible interval)",y=NULL,colour=NULL)+theme_bw(base_size=12)+theme(legend.position="top")
ggsave(file.path(OUT,"Figure2_coefficients.png"),(sc|fp)+plot_layout(widths=c(1,1.4))+plot_annotation(tag_levels="A")&theme(plot.tag=element_text(size=22,face="bold")),width=13,height=6.5,dpi=300,bg="white")
cat(cor(d$RR_m,d$RR_f,method="spearman"),"\n")
