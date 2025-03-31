//------------------------------------------------------------------------------
// RMSEFactory - the RMSE factory 
//------------------------------------------------------------------------------
// Copyright:	See the COPYRIGHT file.
//------------------------------------------------------------------------------
// Notes:	This class basically defines the RMSE factory.
//------------------------------------------------------------------------------
// History:
// 
// 7 Feb 2025   Zhengtao Cui University of Texas at Arlington	
//					Created initial version.
//------------------------------------------------------------------------------
//
//

#include <memory>
#include "RMSEFactory.h"
#include "RMSE.h"

std::unique_ptr<Evaluation> 
      RMSEFactory::createEvaluation() const
{

      return std::make_unique<RMSE>();
}

RMSEFactory* RMSEFactory::clone() const
{
      return new RMSEFactory();
}
